"""
DOE Statistical Analysis
Model fitting, ANOVA, effect calculations, and optimization
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
from scipy import stats
from scipy.optimize import minimize


class DOEAnalyzer:
    """Statistical analysis for DOE data."""

    def __init__(self):
        self.model = None
        self.coefficients = None
        self.factor_names = None
        self.response_name = None
        self.data = None
        self.model_type = None
        self.statistics = {}

    def fit_model(self, data: pd.DataFrame,
                  factors: List[str],
                  response: str,
                  model_type: str = 'quadratic') -> Dict:
        """
        Fit a regression model to DOE data.

        Args:
            data: DataFrame with experimental data
            factors: List of factor column names
            response: Response column name
            model_type: 'linear', 'interaction', or 'quadratic'

        Returns:
            Dict with model results
        """
        self.data = data.copy()
        self.factor_names = factors
        self.response_name = response
        self.model_type = model_type

        # Get factor values (use coded if available, otherwise standardize)
        X_factors = []
        for factor in factors:
            coded_col = f'{factor}_coded'
            if coded_col in data.columns:
                X_factors.append(data[coded_col].values)
            else:
                # Standardize to [-1, 1]
                vals = data[factor].values
                center = (vals.max() + vals.min()) / 2
                half_range = (vals.max() - vals.min()) / 2
                if half_range > 0:
                    X_factors.append((vals - center) / half_range)
                else:
                    X_factors.append(vals - center)

        X_factors = np.column_stack(X_factors)
        y = data[response].values

        # Remove rows with NaN
        valid_mask = ~np.isnan(y)
        X_factors = X_factors[valid_mask]
        y = y[valid_mask]

        if len(y) == 0:
            raise ValueError("No valid response data")

        # Build design matrix based on model type
        X = self._build_design_matrix(X_factors, model_type)

        # Fit using least squares
        coefficients, residuals, rank, s = np.linalg.lstsq(X, y, rcond=None)

        self.coefficients = coefficients

        # Calculate predictions and residuals
        y_pred = X @ coefficients
        residuals = y - y_pred

        # Calculate statistics
        n = len(y)
        p = len(coefficients)

        ss_total = np.sum((y - np.mean(y)) ** 2)
        ss_residual = np.sum(residuals ** 2)
        ss_regression = ss_total - ss_residual

        r_squared = 1 - (ss_residual / ss_total) if ss_total > 0 else 0
        adj_r_squared = 1 - (1 - r_squared) * (n - 1) / (n - p - 1) if n > p + 1 else r_squared

        # Mean squared error
        mse = ss_residual / (n - p) if n > p else 0
        rmse = np.sqrt(mse)

        # Store results
        self.statistics = {
            'r_squared': r_squared,
            'adj_r_squared': adj_r_squared,
            'rmse': rmse,
            'n_observations': n,
            'n_parameters': p,
            'ss_total': ss_total,
            'ss_regression': ss_regression,
            'ss_residual': ss_residual,
        }

        # Build coefficient table
        coef_names = self._get_coefficient_names(factors, model_type)
        coef_table = pd.DataFrame({
            'Term': coef_names,
            'Coefficient': coefficients,
        })

        # Calculate standard errors if possible
        if n > p and mse > 0:
            try:
                var_coef = mse * np.linalg.inv(X.T @ X).diagonal()
                se_coef = np.sqrt(np.abs(var_coef))
                t_values = coefficients / se_coef
                p_values = 2 * (1 - stats.t.cdf(np.abs(t_values), n - p))

                coef_table['Std Error'] = se_coef
                coef_table['t-value'] = t_values
                coef_table['p-value'] = p_values
            except np.linalg.LinAlgError:
                pass

        self.statistics['coefficients'] = coef_table

        return self.statistics

    def _build_design_matrix(self, X_factors: np.ndarray, model_type: str) -> np.ndarray:
        """Build the design matrix for regression."""
        n_samples, n_factors = X_factors.shape
        columns = [np.ones(n_samples)]  # Intercept

        # Main effects
        for i in range(n_factors):
            columns.append(X_factors[:, i])

        if model_type in ['interaction', 'quadratic']:
            # Two-way interactions
            for i in range(n_factors):
                for j in range(i + 1, n_factors):
                    columns.append(X_factors[:, i] * X_factors[:, j])

        if model_type == 'quadratic':
            # Quadratic terms
            for i in range(n_factors):
                columns.append(X_factors[:, i] ** 2)

        return np.column_stack(columns)

    def _get_coefficient_names(self, factors: List[str], model_type: str) -> List[str]:
        """Get names for model coefficients."""
        names = ['Intercept']

        # Main effects
        names.extend(factors)

        if model_type in ['interaction', 'quadratic']:
            # Interactions
            for i, f1 in enumerate(factors):
                for f2 in factors[i + 1:]:
                    names.append(f'{f1}*{f2}')

        if model_type == 'quadratic':
            # Quadratic terms
            for f in factors:
                names.append(f'{f}^2')

        return names

    def get_equation_string(self) -> str:
        """Get the fitted model as a string equation."""
        if self.coefficients is None:
            return "No model fitted"

        coef_names = self._get_coefficient_names(self.factor_names, self.model_type)
        terms = []

        for name, coef in zip(coef_names, self.coefficients):
            if name == 'Intercept':
                terms.append(f"{coef:.4f}")
            else:
                sign = '+' if coef >= 0 else '-'
                terms.append(f"{sign} {abs(coef):.4f}*{name}")

        return f"{self.response_name} = " + " ".join(terms)

    def predict(self, factor_values: Dict[str, float]) -> float:
        """
        Predict response at given factor values.

        Args:
            factor_values: Dict of {factor_name: value}

        Returns:
            Predicted response value
        """
        if self.coefficients is None:
            raise ValueError("No model fitted")

        # Convert to coded values
        coded_values = []
        for factor in self.factor_names:
            val = factor_values[factor]
            # Get original range from data
            if f'{factor}_coded' in self.data.columns:
                # Find actual range
                actual_vals = self.data[factor].values
                center = (actual_vals.max() + actual_vals.min()) / 2
                half_range = (actual_vals.max() - actual_vals.min()) / 2
                if half_range > 0:
                    coded = (val - center) / half_range
                else:
                    coded = 0
            else:
                coded = val
            coded_values.append(coded)

        coded_values = np.array(coded_values).reshape(1, -1)
        X = self._build_design_matrix(coded_values, self.model_type)

        return float(X @ self.coefficients)

    def calculate_main_effects(self) -> pd.DataFrame:
        """Calculate main effects for each factor."""
        if self.data is None or self.response_name is None:
            raise ValueError("No data loaded")

        effects = []
        response = self.data[self.response_name].values

        for factor in self.factor_names:
            coded_col = f'{factor}_coded'
            if coded_col in self.data.columns:
                coded = self.data[coded_col].values
            else:
                vals = self.data[factor].values
                center = (vals.max() + vals.min()) / 2
                half_range = (vals.max() - vals.min()) / 2
                coded = (vals - center) / half_range if half_range > 0 else vals - center

            # Effect = mean at high - mean at low
            high_mask = coded > 0
            low_mask = coded < 0

            if high_mask.any() and low_mask.any():
                high_mean = np.nanmean(response[high_mask])
                low_mean = np.nanmean(response[low_mask])
                effect = high_mean - low_mean
            else:
                effect = 0

            effects.append({
                'Factor': factor,
                'Effect': effect,
                'Low Mean': low_mean if low_mask.any() else np.nan,
                'High Mean': high_mean if high_mask.any() else np.nan,
            })

        return pd.DataFrame(effects)

    def optimize(self, goal: str = 'maximize',
                 constraints: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict:
        """
        Find optimal factor settings.

        Args:
            goal: 'maximize' or 'minimize'
            constraints: Optional dict of {factor: (min, max)} constraints

        Returns:
            Dict with optimal settings and predicted response
        """
        if self.coefficients is None:
            raise ValueError("No model fitted")

        # Get factor ranges from data
        bounds = []
        for factor in self.factor_names:
            if constraints and factor in constraints:
                bounds.append(constraints[factor])
            else:
                vals = self.data[factor].values
                bounds.append((vals.min(), vals.max()))

        def objective(x):
            factor_values = dict(zip(self.factor_names, x))
            pred = self.predict(factor_values)
            return -pred if goal == 'maximize' else pred

        # Initial guess: center of design space
        x0 = [(b[0] + b[1]) / 2 for b in bounds]

        # Optimize
        result = minimize(objective, x0, method='L-BFGS-B', bounds=bounds)

        optimal_factors = dict(zip(self.factor_names, result.x))
        optimal_response = self.predict(optimal_factors)

        return {
            'optimal_factors': optimal_factors,
            'optimal_response': optimal_response,
            'goal': goal,
            'success': result.success,
        }

    def get_surface_data(self, x_factor: str, y_factor: str,
                         hold_values: Optional[Dict[str, float]] = None,
                         n_points: int = 50) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Generate data for surface/contour plots.

        Args:
            x_factor: Factor for X axis
            y_factor: Factor for Y axis
            hold_values: Values for other factors (if any)
            n_points: Number of points per axis

        Returns:
            Tuple of (X, Y, Z) arrays for plotting
        """
        if self.coefficients is None:
            raise ValueError("No model fitted")

        # Get ranges
        x_vals = self.data[x_factor].values
        y_vals = self.data[y_factor].values

        x_range = np.linspace(x_vals.min(), x_vals.max(), n_points)
        y_range = np.linspace(y_vals.min(), y_vals.max(), n_points)

        X, Y = np.meshgrid(x_range, y_range)
        Z = np.zeros_like(X)

        # Default hold values to center
        if hold_values is None:
            hold_values = {}

        for factor in self.factor_names:
            if factor not in [x_factor, y_factor] and factor not in hold_values:
                vals = self.data[factor].values
                hold_values[factor] = (vals.min() + vals.max()) / 2

        # Calculate Z values
        for i in range(n_points):
            for j in range(n_points):
                factor_values = hold_values.copy()
                factor_values[x_factor] = X[i, j]
                factor_values[y_factor] = Y[i, j]
                Z[i, j] = self.predict(factor_values)

        return X, Y, Z


def calculate_desirability(values: List[float],
                           targets: List[Dict],
                           weights: Optional[List[float]] = None) -> float:
    """
    Calculate overall desirability for multiple responses.

    Args:
        values: List of response values
        targets: List of dicts with 'goal' ('maximize', 'minimize', 'target'),
                'lower', 'upper', and optionally 'target' keys
        weights: Optional weights for each response

    Returns:
        Overall desirability (0 to 1)
    """
    if weights is None:
        weights = [1.0] * len(values)

    desirabilities = []

    for val, target in zip(values, targets):
        goal = target.get('goal', 'maximize')
        lower = target.get('lower', val - 1)
        upper = target.get('upper', val + 1)

        if goal == 'maximize':
            if val <= lower:
                d = 0
            elif val >= upper:
                d = 1
            else:
                d = (val - lower) / (upper - lower)

        elif goal == 'minimize':
            if val >= upper:
                d = 0
            elif val <= lower:
                d = 1
            else:
                d = (upper - val) / (upper - lower)

        elif goal == 'target':
            target_val = target.get('target', (lower + upper) / 2)
            if val < lower or val > upper:
                d = 0
            elif val <= target_val:
                d = (val - lower) / (target_val - lower)
            else:
                d = (upper - val) / (upper - target_val)

        else:
            d = 1

        desirabilities.append(d)

    # Geometric mean with weights
    weighted_log_d = sum(w * np.log(d + 1e-10) for w, d in zip(weights, desirabilities))
    overall_d = np.exp(weighted_log_d / sum(weights))

    return overall_d
