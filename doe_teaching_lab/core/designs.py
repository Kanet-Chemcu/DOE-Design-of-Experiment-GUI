"""
DOE Design Generators
Generates experimental designs: Full Factorial, Fractional Factorial, CCD, Box-Behnken
"""

import numpy as np
import pandas as pd
from itertools import product
from typing import List, Dict, Tuple, Optional


class DOEDesigner:
    """Generator for various Design of Experiments designs."""

    @staticmethod
    def full_factorial(factors: Dict[str, Tuple[float, float]],
                       levels: int = 2,
                       center_points: int = 0,
                       randomize: bool = False) -> pd.DataFrame:
        """
        Generate a full factorial design.

        Args:
            factors: Dict of {factor_name: (low_level, high_level)}
            levels: Number of levels (2 or 3)
            center_points: Number of center point replicates
            randomize: Whether to randomize run order

        Returns:
            DataFrame with design matrix
        """
        factor_names = list(factors.keys())
        n_factors = len(factor_names)

        if levels == 2:
            # 2^k factorial: coded levels -1 and +1
            coded_levels = [-1, 1]
        elif levels == 3:
            # 3^k factorial: coded levels -1, 0, +1
            coded_levels = [-1, 0, 1]
        else:
            raise ValueError("Only 2 or 3 levels supported")

        # Generate all combinations
        combinations = list(product(coded_levels, repeat=n_factors))

        # Create coded design matrix
        coded_design = np.array(combinations)

        # Convert to actual values
        actual_design = np.zeros_like(coded_design, dtype=float)
        for i, (name, (low, high)) in enumerate(factors.items()):
            center = (low + high) / 2
            half_range = (high - low) / 2
            actual_design[:, i] = center + coded_design[:, i] * half_range

        # Create DataFrame
        df = pd.DataFrame(actual_design, columns=factor_names)

        # Add coded columns
        for i, name in enumerate(factor_names):
            df[f'{name}_coded'] = coded_design[:, i]

        # Add center points
        if center_points > 0:
            center_row = {}
            for name, (low, high) in factors.items():
                center_row[name] = (low + high) / 2
                center_row[f'{name}_coded'] = 0

            center_df = pd.DataFrame([center_row] * center_points)
            df = pd.concat([df, center_df], ignore_index=True)

        # Add run number
        df.insert(0, 'Run', range(1, len(df) + 1))

        # Add response column (empty)
        df['Response'] = np.nan

        if randomize:
            df = df.sample(frac=1).reset_index(drop=True)
            df['Run'] = range(1, len(df) + 1)

        return df

    @staticmethod
    def fractional_factorial(factors: Dict[str, Tuple[float, float]],
                            resolution: str = 'IV',
                            center_points: int = 0,
                            randomize: bool = False) -> pd.DataFrame:
        """
        Generate a fractional factorial design (2^(k-p)).

        Args:
            factors: Dict of {factor_name: (low_level, high_level)}
            resolution: Design resolution ('III', 'IV', 'V')
            center_points: Number of center point replicates
            randomize: Whether to randomize run order

        Returns:
            DataFrame with design matrix
        """
        factor_names = list(factors.keys())
        n_factors = len(factor_names)

        # Define generators for common fractional designs
        # Format: {n_factors: (n_runs, generators)}
        fractional_designs = {
            3: {  # 2^(3-1) = 4 runs, Resolution III
                'III': np.array([[-1, -1, 1], [-1, 1, -1], [1, -1, -1], [1, 1, 1]])
            },
            4: {  # 2^(4-1) = 8 runs, Resolution IV
                'IV': np.array([
                    [-1, -1, -1, -1], [-1, -1, 1, 1], [-1, 1, -1, 1], [-1, 1, 1, -1],
                    [1, -1, -1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, 1, 1, 1]
                ])
            },
            5: {  # 2^(5-1) = 16 runs, Resolution V
                'V': None,  # Will use full factorial subset
                'IV': np.array([  # 2^(5-2) = 8 runs
                    [-1, -1, -1, 1, 1], [-1, -1, 1, -1, -1], [-1, 1, -1, -1, 1],
                    [-1, 1, 1, 1, -1], [1, -1, -1, -1, -1], [1, -1, 1, 1, 1],
                    [1, 1, -1, 1, -1], [1, 1, 1, -1, 1]
                ])
            }
        }

        # Get appropriate design or fall back to full factorial
        if n_factors in fractional_designs and resolution in fractional_designs[n_factors]:
            coded_design = fractional_designs[n_factors][resolution]
            if coded_design is None:
                # Fall back to full factorial
                return DOEDesigner.full_factorial(factors, 2, center_points, randomize)
        else:
            # For unsupported combinations, use full factorial
            return DOEDesigner.full_factorial(factors, 2, center_points, randomize)

        # Convert to actual values
        actual_design = np.zeros_like(coded_design, dtype=float)
        for i, (name, (low, high)) in enumerate(factors.items()):
            center = (low + high) / 2
            half_range = (high - low) / 2
            actual_design[:, i] = center + coded_design[:, i] * half_range

        # Create DataFrame
        df = pd.DataFrame(actual_design, columns=factor_names)

        # Add coded columns
        for i, name in enumerate(factor_names):
            df[f'{name}_coded'] = coded_design[:, i]

        # Add center points
        if center_points > 0:
            center_row = {}
            for name, (low, high) in factors.items():
                center_row[name] = (low + high) / 2
                center_row[f'{name}_coded'] = 0

            center_df = pd.DataFrame([center_row] * center_points)
            df = pd.concat([df, center_df], ignore_index=True)

        # Add run number and response
        df.insert(0, 'Run', range(1, len(df) + 1))
        df['Response'] = np.nan

        if randomize:
            df = df.sample(frac=1).reset_index(drop=True)
            df['Run'] = range(1, len(df) + 1)

        return df

    @staticmethod
    def central_composite(factors: Dict[str, Tuple[float, float]],
                         alpha: str = 'rotatable',
                         center_points: int = 3,
                         face_centered: bool = False,
                         randomize: bool = False) -> pd.DataFrame:
        """
        Generate a Central Composite Design (CCD).

        Args:
            factors: Dict of {factor_name: (low_level, high_level)}
            alpha: 'rotatable', 'orthogonal', or numeric value
            center_points: Number of center point replicates
            face_centered: If True, use alpha=1 (face-centered)
            randomize: Whether to randomize run order

        Returns:
            DataFrame with design matrix
        """
        factor_names = list(factors.keys())
        n_factors = len(factor_names)

        # Calculate alpha
        if face_centered:
            alpha_value = 1.0
        elif alpha == 'rotatable':
            # Alpha for rotatability: (2^k)^(1/4)
            alpha_value = (2 ** n_factors) ** 0.25
        elif alpha == 'orthogonal':
            # Simplified orthogonal alpha
            alpha_value = np.sqrt(n_factors)
        else:
            alpha_value = float(alpha)

        design_points = []

        # 1. Factorial points (2^k)
        factorial_levels = [-1, 1]
        factorial_points = list(product(factorial_levels, repeat=n_factors))
        design_points.extend(factorial_points)

        # 2. Axial (star) points (2k points)
        for i in range(n_factors):
            # Low axial point
            point_low = [0] * n_factors
            point_low[i] = -alpha_value
            design_points.append(tuple(point_low))

            # High axial point
            point_high = [0] * n_factors
            point_high[i] = alpha_value
            design_points.append(tuple(point_high))

        # 3. Center points
        center_point = tuple([0] * n_factors)
        for _ in range(center_points):
            design_points.append(center_point)

        # Convert to numpy array
        coded_design = np.array(design_points)

        # Convert to actual values
        actual_design = np.zeros_like(coded_design, dtype=float)
        for i, (name, (low, high)) in enumerate(factors.items()):
            center = (low + high) / 2
            half_range = (high - low) / 2
            actual_design[:, i] = center + coded_design[:, i] * half_range

        # Create DataFrame
        df = pd.DataFrame(actual_design, columns=factor_names)

        # Add coded columns
        for i, name in enumerate(factor_names):
            df[f'{name}_coded'] = coded_design[:, i]

        # Add point type
        n_factorial = 2 ** n_factors
        n_axial = 2 * n_factors
        point_types = ['Factorial'] * n_factorial + ['Axial'] * n_axial + ['Center'] * center_points
        df['Point_Type'] = point_types

        # Add run number and response
        df.insert(0, 'Run', range(1, len(df) + 1))
        df['Response'] = np.nan

        if randomize:
            df = df.sample(frac=1).reset_index(drop=True)
            df['Run'] = range(1, len(df) + 1)

        return df

    @staticmethod
    def box_behnken(factors: Dict[str, Tuple[float, float]],
                    center_points: int = 3,
                    randomize: bool = False) -> pd.DataFrame:
        """
        Generate a Box-Behnken Design.

        Args:
            factors: Dict of {factor_name: (low_level, high_level)}
            center_points: Number of center point replicates
            randomize: Whether to randomize run order

        Returns:
            DataFrame with design matrix
        """
        factor_names = list(factors.keys())
        n_factors = len(factor_names)

        if n_factors < 3:
            raise ValueError("Box-Behnken requires at least 3 factors")

        # Box-Behnken designs for 3, 4, and 5 factors
        bb_designs = {
            3: [
                (-1, -1, 0), (-1, 1, 0), (1, -1, 0), (1, 1, 0),
                (-1, 0, -1), (-1, 0, 1), (1, 0, -1), (1, 0, 1),
                (0, -1, -1), (0, -1, 1), (0, 1, -1), (0, 1, 1),
            ],
            4: [
                (-1, -1, 0, 0), (-1, 1, 0, 0), (1, -1, 0, 0), (1, 1, 0, 0),
                (0, 0, -1, -1), (0, 0, -1, 1), (0, 0, 1, -1), (0, 0, 1, 1),
                (-1, 0, -1, 0), (-1, 0, 1, 0), (1, 0, -1, 0), (1, 0, 1, 0),
                (0, -1, 0, -1), (0, -1, 0, 1), (0, 1, 0, -1), (0, 1, 0, 1),
                (-1, 0, 0, -1), (-1, 0, 0, 1), (1, 0, 0, -1), (1, 0, 0, 1),
                (0, -1, -1, 0), (0, -1, 1, 0), (0, 1, -1, 0), (0, 1, 1, 0),
            ],
            5: [
                (-1, -1, 0, 0, 0), (-1, 1, 0, 0, 0), (1, -1, 0, 0, 0), (1, 1, 0, 0, 0),
                (-1, 0, -1, 0, 0), (-1, 0, 1, 0, 0), (1, 0, -1, 0, 0), (1, 0, 1, 0, 0),
                (-1, 0, 0, -1, 0), (-1, 0, 0, 1, 0), (1, 0, 0, -1, 0), (1, 0, 0, 1, 0),
                (-1, 0, 0, 0, -1), (-1, 0, 0, 0, 1), (1, 0, 0, 0, -1), (1, 0, 0, 0, 1),
                (0, -1, -1, 0, 0), (0, -1, 1, 0, 0), (0, 1, -1, 0, 0), (0, 1, 1, 0, 0),
                (0, -1, 0, -1, 0), (0, -1, 0, 1, 0), (0, 1, 0, -1, 0), (0, 1, 0, 1, 0),
                (0, -1, 0, 0, -1), (0, -1, 0, 0, 1), (0, 1, 0, 0, -1), (0, 1, 0, 0, 1),
                (0, 0, -1, -1, 0), (0, 0, -1, 1, 0), (0, 0, 1, -1, 0), (0, 0, 1, 1, 0),
                (0, 0, -1, 0, -1), (0, 0, -1, 0, 1), (0, 0, 1, 0, -1), (0, 0, 1, 0, 1),
                (0, 0, 0, -1, -1), (0, 0, 0, -1, 1), (0, 0, 0, 1, -1), (0, 0, 0, 1, 1),
            ]
        }

        if n_factors not in bb_designs:
            raise ValueError(f"Box-Behnken design for {n_factors} factors not implemented")

        # Make a copy to avoid modifying the original
        design_points = list(bb_designs[n_factors])
        n_edge = len(design_points)  # Store before adding center points

        # Add center points
        center_point = tuple([0] * n_factors)
        for _ in range(center_points):
            design_points.append(center_point)

        # Convert to numpy array
        coded_design = np.array(design_points)

        # Convert to actual values
        actual_design = np.zeros_like(coded_design, dtype=float)
        for i, (name, (low, high)) in enumerate(factors.items()):
            center = (low + high) / 2
            half_range = (high - low) / 2
            actual_design[:, i] = center + coded_design[:, i] * half_range

        # Create DataFrame
        df = pd.DataFrame(actual_design, columns=factor_names)

        # Add coded columns
        for i, name in enumerate(factor_names):
            df[f'{name}_coded'] = coded_design[:, i]

        # Add point type
        point_types = ['Edge'] * n_edge + ['Center'] * center_points
        df['Point_Type'] = point_types

        # Add run number and response
        df.insert(0, 'Run', range(1, len(df) + 1))
        df['Response'] = np.nan

        if randomize:
            df = df.sample(frac=1).reset_index(drop=True)
            df['Run'] = range(1, len(df) + 1)

        return df

    @staticmethod
    def get_design_info(design_type: str, n_factors: int) -> Dict:
        """
        Get information about a design type.

        Args:
            design_type: 'factorial', 'ccd', 'box_behnken'
            n_factors: Number of factors

        Returns:
            Dict with design information
        """
        info = {
            'design_type': design_type,
            'n_factors': n_factors,
        }

        if design_type == 'factorial':
            info['n_runs'] = 2 ** n_factors
            info['description'] = f"2^{n_factors} Full Factorial Design"
            info['can_estimate'] = ['Main effects', 'All interactions']

        elif design_type == 'ccd':
            n_factorial = 2 ** n_factors
            n_axial = 2 * n_factors
            n_center = 3  # typical
            info['n_runs'] = n_factorial + n_axial + n_center
            info['description'] = f"Central Composite Design (CCD)"
            info['can_estimate'] = ['Main effects', 'Interactions', 'Quadratic effects']
            info['components'] = {
                'factorial': n_factorial,
                'axial': n_axial,
                'center': n_center
            }

        elif design_type == 'box_behnken':
            bb_runs = {3: 12, 4: 24, 5: 40}
            n_edge = bb_runs.get(n_factors, 0)
            n_center = 3
            info['n_runs'] = n_edge + n_center
            info['description'] = "Box-Behnken Design"
            info['can_estimate'] = ['Main effects', 'Interactions', 'Quadratic effects']

        return info
