"""
Analysis Tab for DOE Teaching Lab
Model fitting and statistical analysis
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.analysis import DOEAnalyzer


class AnalysisTab:
    """Analysis tab for model fitting and effect analysis."""

    def __init__(self, parent, shared_data):
        self.parent = parent
        self.shared_data = shared_data
        self.frame = ttk.Frame(parent, padding="10")

        self.analyzer = DOEAnalyzer()
        self.create_widgets()

    def create_widgets(self):
        """Create all widgets for the Analysis tab."""
        # Top section - Model controls
        control_frame = ttk.LabelFrame(self.frame, text="Model Fitting", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # Model type selection
        type_frame = ttk.Frame(control_frame)
        type_frame.pack(fill=tk.X)

        ttk.Label(type_frame, text="Model Type:").pack(side=tk.LEFT)
        self.model_type_var = tk.StringVar(value="quadratic")
        models = [("Linear", "linear"), ("With Interactions", "interaction"),
                 ("Quadratic (RSM)", "quadratic")]

        for text, value in models:
            ttk.Radiobutton(type_frame, text=text, variable=self.model_type_var,
                           value=value).pack(side=tk.LEFT, padx=10)

        ttk.Button(type_frame, text="Fit Model",
                  command=self.fit_model).pack(side=tk.RIGHT, padx=10)

        # Model equation display
        eq_frame = ttk.LabelFrame(self.frame, text="Model Equation", padding="10")
        eq_frame.pack(fill=tk.X, pady=(0, 10))

        self.equation_var = tk.StringVar(value="No model fitted yet")
        ttk.Label(eq_frame, textvariable=self.equation_var,
                 font=('Courier', 10), wraplength=800).pack(anchor=tk.W)

        # Statistics display
        self.stats_var = tk.StringVar(value="")
        ttk.Label(eq_frame, textvariable=self.stats_var,
                 font=('Courier', 10)).pack(anchor=tk.W, pady=(10, 0))

        # Main content area - split into coefficients table and plots
        content_frame = ttk.Frame(self.frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left - Coefficient table
        left_frame = ttk.LabelFrame(content_frame, text="Coefficients", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.coef_tree = ttk.Treeview(
            left_frame,
            columns=('term', 'coef', 'se', 'tval', 'pval'),
            show='headings',
            height=10
        )
        self.coef_tree.heading('term', text='Term')
        self.coef_tree.heading('coef', text='Coefficient')
        self.coef_tree.heading('se', text='Std Error')
        self.coef_tree.heading('tval', text='t-value')
        self.coef_tree.heading('pval', text='p-value')

        self.coef_tree.column('term', width=100)
        self.coef_tree.column('coef', width=80)
        self.coef_tree.column('se', width=80)
        self.coef_tree.column('tval', width=70)
        self.coef_tree.column('pval', width=70)

        self.coef_tree.pack(fill=tk.BOTH, expand=True)

        # Right - Plot area
        right_frame = ttk.LabelFrame(content_frame, text="Effect Plots", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Plot type selection
        plot_select_frame = ttk.Frame(right_frame)
        plot_select_frame.pack(fill=tk.X, pady=(0, 10))

        self.plot_type_var = tk.StringVar(value="main_effects")
        ttk.Radiobutton(plot_select_frame, text="Main Effects",
                       variable=self.plot_type_var, value="main_effects",
                       command=self.update_plot).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(plot_select_frame, text="Pareto",
                       variable=self.plot_type_var, value="pareto",
                       command=self.update_plot).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(plot_select_frame, text="Residuals",
                       variable=self.plot_type_var, value="residuals",
                       command=self.update_plot).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(plot_select_frame, text="Actual vs Predicted",
                       variable=self.plot_type_var, value="actual_pred",
                       command=self.update_plot).pack(side=tk.LEFT, padx=5)

        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(5, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def refresh_data(self):
        """Refresh when tab is selected."""
        pass  # Data is loaded when fit is clicked

    def fit_model(self):
        """Fit the regression model."""
        data = self.shared_data.get('data')
        if data is None:
            messagebox.showerror("Error", "No data available. Please load data first.")
            return

        response_col = self.shared_data.get('response_col', 'Response')
        if response_col not in data.columns:
            # Try to find a response column
            for col in ['Response', 'Y', 'response', 'y']:
                if col in data.columns:
                    response_col = col
                    break
            else:
                messagebox.showerror("Error", "No response column found in data")
                return

        # Get factor columns (exclude Run, Response, coded columns, Point_Type)
        exclude_patterns = ['Run', response_col, '_coded', 'Point_Type']
        factors = [col for col in data.columns
                  if not any(pat in col for pat in exclude_patterns)]

        if len(factors) < 1:
            messagebox.showerror("Error", "No factor columns found in data")
            return

        model_type = self.model_type_var.get()

        try:
            stats = self.analyzer.fit_model(data, factors, response_col, model_type)

            # Update equation display
            equation = self.analyzer.get_equation_string()
            self.equation_var.set(equation)

            # Update statistics display
            stats_text = (
                f"R² = {stats['r_squared']:.4f}    "
                f"Adj R² = {stats['adj_r_squared']:.4f}    "
                f"RMSE = {stats['rmse']:.4f}    "
                f"n = {stats['n_observations']}"
            )
            self.stats_var.set(stats_text)

            # Update coefficient table
            self.update_coefficient_table(stats['coefficients'])

            # Store analyzer in shared data
            self.shared_data['model'] = self.analyzer

            # Update plot
            self.update_plot()

            messagebox.showinfo("Success", "Model fitted successfully")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fit model: {str(e)}")

    def update_coefficient_table(self, coef_df):
        """Update the coefficient table."""
        # Clear existing
        self.coef_tree.delete(*self.coef_tree.get_children())

        for _, row in coef_df.iterrows():
            values = [row['Term'], f"{row['Coefficient']:.4f}"]

            if 'Std Error' in coef_df.columns:
                values.extend([
                    f"{row['Std Error']:.4f}",
                    f"{row['t-value']:.3f}",
                    f"{row['p-value']:.4f}" if row['p-value'] >= 0.0001 else "<0.0001"
                ])
            else:
                values.extend(["-", "-", "-"])

            # Highlight significant terms
            tag = 'significant' if 'p-value' in coef_df.columns and row.get('p-value', 1) < 0.05 else ''
            self.coef_tree.insert('', 'end', values=values, tags=(tag,))

        self.coef_tree.tag_configure('significant', background='lightyellow')

    def update_plot(self):
        """Update the effect plot."""
        plot_type = self.plot_type_var.get()

        self.ax.clear()

        if self.analyzer.coefficients is None:
            self.ax.text(0.5, 0.5, 'Fit a model first', ha='center', va='center',
                        transform=self.ax.transAxes)
            self.canvas.draw()
            return

        try:
            if plot_type == "main_effects":
                self.plot_main_effects()
            elif plot_type == "pareto":
                self.plot_pareto()
            elif plot_type == "residuals":
                self.plot_residuals()
            elif plot_type == "actual_pred":
                self.plot_actual_vs_predicted()

            self.fig.tight_layout()
            self.canvas.draw()

        except Exception as e:
            self.ax.text(0.5, 0.5, f'Error: {str(e)}', ha='center', va='center',
                        transform=self.ax.transAxes)
            self.canvas.draw()

    def plot_main_effects(self):
        """Plot main effects."""
        effects_df = self.analyzer.calculate_main_effects()

        factors = effects_df['Factor'].tolist()
        effects = effects_df['Effect'].tolist()

        colors = ['green' if e >= 0 else 'red' for e in effects]

        bars = self.ax.barh(factors, effects, color=colors, alpha=0.7)
        self.ax.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
        self.ax.set_xlabel('Effect')
        self.ax.set_title('Main Effects')

        # Add value labels
        for bar, effect in zip(bars, effects):
            x_pos = bar.get_width()
            self.ax.text(x_pos, bar.get_y() + bar.get_height()/2,
                        f'{effect:.2f}', va='center', ha='left' if effect >= 0 else 'right',
                        fontsize=9)

    def plot_pareto(self):
        """Plot Pareto chart of effects."""
        if 'coefficients' not in self.analyzer.statistics:
            return

        coef_df = self.analyzer.statistics['coefficients']

        # Get effects (exclude intercept)
        effects = coef_df[coef_df['Term'] != 'Intercept'].copy()
        effects['Abs_Coef'] = effects['Coefficient'].abs()
        effects = effects.sort_values('Abs_Coef', ascending=True)

        terms = effects['Term'].tolist()
        abs_coefs = effects['Abs_Coef'].tolist()

        colors = ['green' if c >= 0 else 'red'
                 for c in effects['Coefficient'].tolist()]

        self.ax.barh(terms, abs_coefs, color=colors, alpha=0.7)
        self.ax.set_xlabel('|Coefficient|')
        self.ax.set_title('Pareto Chart of Effects')

    def plot_residuals(self):
        """Plot residuals vs predicted."""
        data = self.analyzer.data
        response = data[self.analyzer.response_name].values
        factors = self.analyzer.factor_names

        # Get predictions
        predicted = []
        for _, row in data.iterrows():
            factor_values = {f: row[f] for f in factors}
            try:
                pred = self.analyzer.predict(factor_values)
                predicted.append(pred)
            except:
                predicted.append(np.nan)

        predicted = np.array(predicted)
        residuals = response - predicted

        # Remove NaN values
        valid = ~(np.isnan(response) | np.isnan(predicted))
        predicted = predicted[valid]
        residuals = residuals[valid]

        self.ax.scatter(predicted, residuals, alpha=0.7, edgecolors='black')
        self.ax.axhline(y=0, color='red', linestyle='--', linewidth=1)
        self.ax.set_xlabel('Predicted')
        self.ax.set_ylabel('Residual')
        self.ax.set_title('Residuals vs Predicted')

    def plot_actual_vs_predicted(self):
        """Plot actual vs predicted values."""
        data = self.analyzer.data
        response = data[self.analyzer.response_name].values
        factors = self.analyzer.factor_names

        # Get predictions
        predicted = []
        for _, row in data.iterrows():
            factor_values = {f: row[f] for f in factors}
            try:
                pred = self.analyzer.predict(factor_values)
                predicted.append(pred)
            except:
                predicted.append(np.nan)

        predicted = np.array(predicted)

        # Remove NaN values
        valid = ~(np.isnan(response) | np.isnan(predicted))
        actual = response[valid]
        predicted = predicted[valid]

        self.ax.scatter(actual, predicted, alpha=0.7, edgecolors='black')

        # Add diagonal line
        min_val = min(actual.min(), predicted.min())
        max_val = max(actual.max(), predicted.max())
        self.ax.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=1)

        self.ax.set_xlabel('Actual')
        self.ax.set_ylabel('Predicted')
        self.ax.set_title('Actual vs Predicted')
