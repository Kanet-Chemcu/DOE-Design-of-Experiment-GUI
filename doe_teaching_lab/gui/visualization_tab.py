"""
Visualization Tab for DOE Teaching Lab
Response surface plots and optimization
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from mpl_toolkits.mplot3d import Axes3D


class VisualizationTab:
    """Visualization tab for response surfaces and optimization."""

    def __init__(self, parent, shared_data):
        self.parent = parent
        self.shared_data = shared_data
        self.frame = ttk.Frame(parent, padding="10")

        self.create_widgets()

    def create_widgets(self):
        """Create all widgets for the Visualization tab."""
        # Top controls
        control_frame = ttk.LabelFrame(self.frame, text="Plot Settings", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # Factor selection
        factor_frame = ttk.Frame(control_frame)
        factor_frame.pack(fill=tk.X)

        ttk.Label(factor_frame, text="X-Axis:").pack(side=tk.LEFT)
        self.x_factor_var = tk.StringVar()
        self.x_combo = ttk.Combobox(factor_frame, textvariable=self.x_factor_var,
                                    state="readonly", width=15)
        self.x_combo.pack(side=tk.LEFT, padx=(5, 15))

        ttk.Label(factor_frame, text="Y-Axis:").pack(side=tk.LEFT)
        self.y_factor_var = tk.StringVar()
        self.y_combo = ttk.Combobox(factor_frame, textvariable=self.y_factor_var,
                                    state="readonly", width=15)
        self.y_combo.pack(side=tk.LEFT, padx=(5, 15))

        # Hold factor frame
        self.hold_frame = ttk.Frame(control_frame)
        self.hold_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(self.hold_frame, text="Hold factors at:").pack(side=tk.LEFT)
        self.hold_widgets = {}  # Will be populated dynamically

        # Plot type and generate
        plot_frame = ttk.Frame(control_frame)
        plot_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(plot_frame, text="Plot Type:").pack(side=tk.LEFT)
        self.plot_type_var = tk.StringVar(value="surface")
        ttk.Radiobutton(plot_frame, text="Surface", variable=self.plot_type_var,
                       value="surface").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(plot_frame, text="Contour", variable=self.plot_type_var,
                       value="contour").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(plot_frame, text="Heatmap", variable=self.plot_type_var,
                       value="heatmap").pack(side=tk.LEFT, padx=5)

        ttk.Button(plot_frame, text="Generate Plot",
                  command=self.generate_plot).pack(side=tk.RIGHT, padx=10)

        # Main content - Plot and Optimization
        content_frame = ttk.Frame(self.frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Plot area (left)
        plot_frame = ttk.LabelFrame(content_frame, text="Response Surface", padding="5")
        plot_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.fig = plt.Figure(figsize=(6, 5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Add toolbar
        toolbar_frame = ttk.Frame(plot_frame)
        toolbar_frame.pack(fill=tk.X)
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.toolbar.update()

        # Optimization panel (right)
        opt_frame = ttk.LabelFrame(content_frame, text="Optimization", padding="10")
        opt_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))

        # Optimization goal
        ttk.Label(opt_frame, text="Goal:").pack(anchor=tk.W)
        self.opt_goal_var = tk.StringVar(value="maximize")
        ttk.Radiobutton(opt_frame, text="Maximize", variable=self.opt_goal_var,
                       value="maximize").pack(anchor=tk.W)
        ttk.Radiobutton(opt_frame, text="Minimize", variable=self.opt_goal_var,
                       value="minimize").pack(anchor=tk.W)

        ttk.Separator(opt_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        ttk.Button(opt_frame, text="Find Optimum",
                  command=self.find_optimum).pack(fill=tk.X, pady=5)

        # Optimum result display
        self.opt_result_frame = ttk.LabelFrame(opt_frame, text="Optimal Conditions", padding="10")
        self.opt_result_frame.pack(fill=tk.X, pady=(10, 0))

        self.opt_result_var = tk.StringVar(value="Click 'Find Optimum'\nto calculate")
        ttk.Label(self.opt_result_frame, textvariable=self.opt_result_var,
                 font=('Courier', 9), justify=tk.LEFT).pack(anchor=tk.W)

        ttk.Separator(opt_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Prediction at point
        pred_frame = ttk.LabelFrame(opt_frame, text="Predict at Point", padding="10")
        pred_frame.pack(fill=tk.X, pady=(0, 10))

        self.pred_entries = {}
        self.pred_container = ttk.Frame(pred_frame)
        self.pred_container.pack(fill=tk.X)

        ttk.Button(pred_frame, text="Predict",
                  command=self.predict_at_point).pack(fill=tk.X, pady=(10, 0))

        self.pred_result_var = tk.StringVar(value="")
        ttk.Label(pred_frame, textvariable=self.pred_result_var,
                 font=('Courier', 10, 'bold')).pack(anchor=tk.W, pady=(5, 0))

    def refresh_data(self):
        """Refresh when tab is selected."""
        model = self.shared_data.get('model')
        if model is None or model.factor_names is None:
            return

        factors = model.factor_names

        # Update factor combos
        self.x_combo['values'] = factors
        self.y_combo['values'] = factors

        if len(factors) >= 2:
            self.x_factor_var.set(factors[0])
            self.y_factor_var.set(factors[1])

        # Update hold factor widgets
        for widget in self.hold_frame.winfo_children()[1:]:  # Skip the label
            widget.destroy()
        self.hold_widgets.clear()

        for factor in factors:
            frame = ttk.Frame(self.hold_frame)
            frame.pack(side=tk.LEFT, padx=5)
            ttk.Label(frame, text=f"{factor}:").pack(side=tk.LEFT)

            # Get factor range
            data = model.data
            vals = data[factor].values
            center = (vals.min() + vals.max()) / 2

            var = tk.StringVar(value=f"{center:.2f}")
            entry = ttk.Entry(frame, textvariable=var, width=8)
            entry.pack(side=tk.LEFT)
            self.hold_widgets[factor] = var

        # Update prediction entries
        for widget in self.pred_container.winfo_children():
            widget.destroy()
        self.pred_entries.clear()

        for i, factor in enumerate(factors):
            row = i // 2
            col = i % 2

            frame = ttk.Frame(self.pred_container)
            frame.grid(row=row, column=col, padx=5, pady=2, sticky='w')

            ttk.Label(frame, text=f"{factor}:", width=12).pack(side=tk.LEFT)
            var = tk.StringVar()
            entry = ttk.Entry(frame, textvariable=var, width=8)
            entry.pack(side=tk.LEFT)
            self.pred_entries[factor] = var

    def generate_plot(self):
        """Generate the response surface plot."""
        model = self.shared_data.get('model')
        if model is None or model.coefficients is None:
            messagebox.showerror("Error", "Please fit a model first in the Analysis tab")
            return

        x_factor = self.x_factor_var.get()
        y_factor = self.y_factor_var.get()

        if not x_factor or not y_factor:
            messagebox.showerror("Error", "Please select X and Y factors")
            return

        if x_factor == y_factor:
            messagebox.showerror("Error", "X and Y factors must be different")
            return

        # Get hold values
        hold_values = {}
        for factor, var in self.hold_widgets.items():
            if factor not in [x_factor, y_factor]:
                try:
                    hold_values[factor] = float(var.get())
                except ValueError:
                    messagebox.showerror("Error", f"Invalid value for {factor}")
                    return

        try:
            # Get surface data
            X, Y, Z = model.get_surface_data(x_factor, y_factor, hold_values, n_points=50)

            # Clear figure
            self.fig.clear()

            plot_type = self.plot_type_var.get()

            if plot_type == "surface":
                ax = self.fig.add_subplot(111, projection='3d')
                surf = ax.plot_surface(X, Y, Z, cmap='viridis', edgecolor='none', alpha=0.8)
                ax.set_xlabel(x_factor)
                ax.set_ylabel(y_factor)
                ax.set_zlabel(model.response_name)
                self.fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)

            elif plot_type == "contour":
                ax = self.fig.add_subplot(111)
                contour = ax.contour(X, Y, Z, levels=15, cmap='viridis')
                ax.clabel(contour, inline=True, fontsize=8)
                contourf = ax.contourf(X, Y, Z, levels=15, cmap='viridis', alpha=0.7)
                ax.set_xlabel(x_factor)
                ax.set_ylabel(y_factor)
                self.fig.colorbar(contourf, ax=ax, label=model.response_name)

            elif plot_type == "heatmap":
                ax = self.fig.add_subplot(111)
                extent = [X.min(), X.max(), Y.min(), Y.max()]
                im = ax.imshow(Z, extent=extent, origin='lower', cmap='viridis', aspect='auto')
                ax.set_xlabel(x_factor)
                ax.set_ylabel(y_factor)
                self.fig.colorbar(im, ax=ax, label=model.response_name)

            ax.set_title(f'Response Surface: {model.response_name}')
            self.fig.tight_layout()
            self.canvas.draw()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate plot: {str(e)}")

    def find_optimum(self):
        """Find optimal factor settings."""
        model = self.shared_data.get('model')
        if model is None or model.coefficients is None:
            messagebox.showerror("Error", "Please fit a model first")
            return

        goal = self.opt_goal_var.get()

        try:
            result = model.optimize(goal=goal)

            if result['success']:
                lines = [f"Goal: {goal.capitalize()}"]
                lines.append("-" * 20)

                for factor, value in result['optimal_factors'].items():
                    lines.append(f"{factor}: {value:.3f}")

                lines.append("-" * 20)
                lines.append(f"Predicted: {result['optimal_response']:.3f}")

                self.opt_result_var.set("\n".join(lines))

                # Mark optimum on plot if contour/heatmap
                if self.plot_type_var.get() in ['contour', 'heatmap']:
                    x_factor = self.x_factor_var.get()
                    y_factor = self.y_factor_var.get()
                    if x_factor in result['optimal_factors'] and y_factor in result['optimal_factors']:
                        ax = self.fig.axes[0]
                        ax.plot(result['optimal_factors'][x_factor],
                               result['optimal_factors'][y_factor],
                               'r*', markersize=15, label='Optimum')
                        ax.legend()
                        self.canvas.draw()
            else:
                self.opt_result_var.set("Optimization failed.\nTry different starting point.")

        except Exception as e:
            messagebox.showerror("Error", f"Optimization failed: {str(e)}")

    def predict_at_point(self):
        """Predict response at specified factor values."""
        model = self.shared_data.get('model')
        if model is None or model.coefficients is None:
            messagebox.showerror("Error", "Please fit a model first")
            return

        try:
            factor_values = {}
            for factor, var in self.pred_entries.items():
                value = var.get()
                if not value:
                    messagebox.showerror("Error", f"Please enter a value for {factor}")
                    return
                factor_values[factor] = float(value)

            prediction = model.predict(factor_values)
            self.pred_result_var.set(f"Predicted: {prediction:.3f}")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")
        except Exception as e:
            messagebox.showerror("Error", f"Prediction failed: {str(e)}")
