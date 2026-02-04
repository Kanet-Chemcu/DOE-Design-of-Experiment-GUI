"""
Design Generator Tab for DOE Teaching Lab
Allows users to create various DOE designs
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.designs import DOEDesigner


class DesignTab:
    """Design Generator tab for creating DOE designs."""

    def __init__(self, parent, shared_data):
        self.parent = parent
        self.shared_data = shared_data
        self.frame = ttk.Frame(parent, padding="10")

        # Factor storage
        self.factors = []  # List of (name, low, high, units) tuples
        self.current_design = None

        self.create_widgets()

    def create_widgets(self):
        """Create all widgets for the Design tab."""
        # Left panel - Design configuration
        left_panel = ttk.Frame(self.frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Design Type Selection
        type_frame = ttk.LabelFrame(left_panel, text="Design Type", padding="10")
        type_frame.pack(fill=tk.X, pady=(0, 10))

        self.design_type_var = tk.StringVar(value="Full Factorial (2^k)")
        design_types = [
            "Full Factorial (2^k)",
            "Full Factorial (3^k)",
            "Fractional Factorial",
            "Central Composite (CCD)",
            "Box-Behnken"
        ]

        ttk.Label(type_frame, text="Select Design:").pack(anchor=tk.W)
        self.design_combo = ttk.Combobox(
            type_frame,
            textvariable=self.design_type_var,
            values=design_types,
            state="readonly",
            width=30
        )
        self.design_combo.pack(fill=tk.X, pady=5)
        self.design_combo.bind('<<ComboboxSelected>>', self.on_design_type_changed)

        # Design info label
        self.design_info_var = tk.StringVar(value="2-level full factorial design testing all combinations")
        ttk.Label(type_frame, textvariable=self.design_info_var, foreground='gray',
                 wraplength=300).pack(anchor=tk.W)

        # Factors Frame
        factors_frame = ttk.LabelFrame(left_panel, text="Factors", padding="10")
        factors_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Factor input row
        input_frame = ttk.Frame(factors_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(input_frame, text="Name:").grid(row=0, column=0, padx=2)
        self.factor_name_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.factor_name_var, width=15).grid(row=0, column=1, padx=2)

        ttk.Label(input_frame, text="Low:").grid(row=0, column=2, padx=2)
        self.factor_low_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.factor_low_var, width=8).grid(row=0, column=3, padx=2)

        ttk.Label(input_frame, text="High:").grid(row=0, column=4, padx=2)
        self.factor_high_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.factor_high_var, width=8).grid(row=0, column=5, padx=2)

        ttk.Label(input_frame, text="Units:").grid(row=0, column=6, padx=2)
        self.factor_units_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.factor_units_var, width=8).grid(row=0, column=7, padx=2)

        ttk.Button(input_frame, text="Add", command=self.add_factor).grid(row=0, column=8, padx=5)

        # Factor list (Treeview)
        self.factor_tree = ttk.Treeview(
            factors_frame,
            columns=('name', 'low', 'high', 'units'),
            show='headings',
            height=5
        )
        self.factor_tree.heading('name', text='Factor Name')
        self.factor_tree.heading('low', text='Low Level')
        self.factor_tree.heading('high', text='High Level')
        self.factor_tree.heading('units', text='Units')

        self.factor_tree.column('name', width=120)
        self.factor_tree.column('low', width=80)
        self.factor_tree.column('high', width=80)
        self.factor_tree.column('units', width=80)

        self.factor_tree.pack(fill=tk.BOTH, expand=True)

        # Remove factor button
        ttk.Button(factors_frame, text="Remove Selected",
                  command=self.remove_factor).pack(anchor=tk.E, pady=(5, 0))

        # Quick add buttons for pharma examples
        example_frame = ttk.Frame(factors_frame)
        example_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(example_frame, text="Quick Add:").pack(side=tk.LEFT)
        ttk.Button(example_frame, text="Tablet Example",
                  command=self.add_tablet_example).pack(side=tk.LEFT, padx=2)
        ttk.Button(example_frame, text="Nanoparticle Example",
                  command=self.add_nanoparticle_example).pack(side=tk.LEFT, padx=2)

        # Options Frame
        options_frame = ttk.LabelFrame(left_panel, text="Options", padding="10")
        options_frame.pack(fill=tk.X, pady=(0, 10))

        self.randomize_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Randomize run order",
                       variable=self.randomize_var).pack(anchor=tk.W)

        center_frame = ttk.Frame(options_frame)
        center_frame.pack(fill=tk.X, pady=5)
        ttk.Label(center_frame, text="Center points:").pack(side=tk.LEFT)
        self.center_points_var = tk.StringVar(value="3")
        ttk.Spinbox(center_frame, textvariable=self.center_points_var,
                   from_=0, to=10, width=5).pack(side=tk.LEFT, padx=5)

        # Generate button
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill=tk.X)

        self.runs_label_var = tk.StringVar(value="Runs required: 0")
        ttk.Label(btn_frame, textvariable=self.runs_label_var,
                 font=('Helvetica', 10, 'bold')).pack(side=tk.LEFT)

        ttk.Button(btn_frame, text="Generate Design",
                  command=self.generate_design).pack(side=tk.RIGHT, padx=5)

        # Right panel - Design Preview
        right_panel = ttk.Frame(self.frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        preview_frame = ttk.LabelFrame(right_panel, text="Design Preview", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True)

        # Design table
        table_frame = ttk.Frame(preview_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.design_tree = ttk.Treeview(table_frame, show='headings', height=15)
        self.design_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL,
                                  command=self.design_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.design_tree.configure(yscrollcommand=scrollbar.set)

        # Export buttons
        export_frame = ttk.Frame(preview_frame)
        export_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(export_frame, text="Export to CSV",
                  command=self.export_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="Copy to Data Tab",
                  command=self.copy_to_data).pack(side=tk.LEFT, padx=5)

    def on_design_type_changed(self, event=None):
        """Update design info when type changes."""
        design_type = self.design_type_var.get()

        info_texts = {
            "Full Factorial (2^k)": "2-level design testing all combinations. Best for screening.",
            "Full Factorial (3^k)": "3-level design with quadratic capability. More runs required.",
            "Fractional Factorial": "Subset of full factorial. Fewer runs but aliased effects.",
            "Central Composite (CCD)": "RSM design with factorial, axial, and center points.",
            "Box-Behnken": "3-level RSM design. No corner points, fewer runs than CCD."
        }

        self.design_info_var.set(info_texts.get(design_type, ""))
        self.update_runs_estimate()

    def add_factor(self):
        """Add a factor to the list."""
        name = self.factor_name_var.get().strip()
        try:
            low = float(self.factor_low_var.get())
            high = float(self.factor_high_var.get())
        except ValueError:
            messagebox.showerror("Error", "Low and High must be numeric values")
            return

        units = self.factor_units_var.get().strip() or "-"

        if not name:
            messagebox.showerror("Error", "Please enter a factor name")
            return

        if low >= high:
            messagebox.showerror("Error", "High level must be greater than Low level")
            return

        # Check for duplicate names
        for f in self.factors:
            if f[0] == name:
                messagebox.showerror("Error", f"Factor '{name}' already exists")
                return

        self.factors.append((name, low, high, units))
        self.factor_tree.insert('', 'end', values=(name, low, high, units))

        # Clear inputs
        self.factor_name_var.set("")
        self.factor_low_var.set("")
        self.factor_high_var.set("")
        self.factor_units_var.set("")

        self.update_runs_estimate()

    def remove_factor(self):
        """Remove selected factor."""
        selected = self.factor_tree.selection()
        if not selected:
            return

        for item in selected:
            values = self.factor_tree.item(item)['values']
            name = values[0]
            self.factors = [f for f in self.factors if f[0] != name]
            self.factor_tree.delete(item)

        self.update_runs_estimate()

    def add_tablet_example(self):
        """Add example factors for tablet formulation."""
        self.factors = []
        for item in self.factor_tree.get_children():
            self.factor_tree.delete(item)

        examples = [
            ("Temperature", 25, 40, "C"),
            ("pH", 5, 7, "-"),
            ("Concentration", 1, 5, "mg/mL"),
        ]

        for name, low, high, units in examples:
            self.factors.append((name, low, high, units))
            self.factor_tree.insert('', 'end', values=(name, low, high, units))

        self.update_runs_estimate()

    def add_nanoparticle_example(self):
        """Add example factors for nanoparticle formulation."""
        self.factors = []
        for item in self.factor_tree.get_children():
            self.factor_tree.delete(item)

        examples = [
            ("Surfactant", 0.5, 2.0, "%"),
            ("Sonication Time", 5, 15, "min"),
            ("Drug Loading", 5, 20, "mg"),
        ]

        for name, low, high, units in examples:
            self.factors.append((name, low, high, units))
            self.factor_tree.insert('', 'end', values=(name, low, high, units))

        self.update_runs_estimate()

    def update_runs_estimate(self):
        """Update the estimated number of runs."""
        n_factors = len(self.factors)
        design_type = self.design_type_var.get()
        center_points = int(self.center_points_var.get() or 0)

        if n_factors == 0:
            runs = 0
        elif "Full Factorial (2^k)" in design_type:
            runs = 2 ** n_factors + center_points
        elif "Full Factorial (3^k)" in design_type:
            runs = 3 ** n_factors + center_points
        elif "Fractional" in design_type:
            runs = 2 ** (n_factors - 1) + center_points if n_factors > 2 else 2 ** n_factors + center_points
        elif "CCD" in design_type:
            runs = 2 ** n_factors + 2 * n_factors + center_points
        elif "Box-Behnken" in design_type:
            bb_runs = {3: 12, 4: 24, 5: 40}
            runs = bb_runs.get(n_factors, 0) + center_points if n_factors >= 3 else 0

        self.runs_label_var.set(f"Runs required: {runs}")

    def generate_design(self):
        """Generate the DOE design."""
        if len(self.factors) < 2:
            messagebox.showerror("Error", "At least 2 factors are required")
            return

        design_type = self.design_type_var.get()
        randomize = self.randomize_var.get()
        center_points = int(self.center_points_var.get() or 0)

        # Build factors dict
        factors_dict = {name: (low, high) for name, low, high, _ in self.factors}

        try:
            if "Full Factorial (2^k)" in design_type:
                df = DOEDesigner.full_factorial(factors_dict, levels=2,
                                                center_points=center_points, randomize=randomize)
            elif "Full Factorial (3^k)" in design_type:
                df = DOEDesigner.full_factorial(factors_dict, levels=3,
                                                center_points=center_points, randomize=randomize)
            elif "Fractional" in design_type:
                df = DOEDesigner.fractional_factorial(factors_dict,
                                                      center_points=center_points, randomize=randomize)
            elif "CCD" in design_type:
                df = DOEDesigner.central_composite(factors_dict,
                                                   center_points=center_points, randomize=randomize)
            elif "Box-Behnken" in design_type:
                if len(self.factors) < 3:
                    messagebox.showerror("Error", "Box-Behnken requires at least 3 factors")
                    return
                df = DOEDesigner.box_behnken(factors_dict,
                                            center_points=center_points, randomize=randomize)
            else:
                messagebox.showerror("Error", "Unknown design type")
                return

            self.current_design = df
            self.display_design(df)

            # Update shared data
            self.shared_data['design'] = df
            self.shared_data['factors'] = {name: (low, high, units)
                                           for name, low, high, units in self.factors}

            messagebox.showinfo("Success", f"Design generated with {len(df)} runs")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate design: {str(e)}")

    def display_design(self, df):
        """Display the design in the treeview."""
        # Clear existing
        self.design_tree.delete(*self.design_tree.get_children())

        # Set up columns (only show actual values, not coded)
        factor_names = [name for name, _, _, _ in self.factors]
        display_cols = ['Run'] + factor_names + ['Response']

        self.design_tree['columns'] = display_cols
        for col in display_cols:
            self.design_tree.heading(col, text=col)
            self.design_tree.column(col, width=80 if col != 'Run' else 50)

        # Add data
        for _, row in df.iterrows():
            values = [row['Run']] + [f"{row[name]:.2f}" for name in factor_names]
            values.append("")  # Empty response
            self.design_tree.insert('', 'end', values=values)

    def export_csv(self):
        """Export design to CSV file."""
        if self.current_design is None:
            messagebox.showerror("Error", "No design to export")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Design"
        )

        if filename:
            # Export only the relevant columns
            factor_names = [name for name, _, _, _ in self.factors]
            export_cols = ['Run'] + factor_names + ['Response']
            export_df = self.current_design[export_cols].copy()
            export_df.to_csv(filename, index=False)
            messagebox.showinfo("Success", f"Design exported to {filename}")

    def copy_to_data(self):
        """Copy design to Data tab."""
        if self.current_design is None:
            messagebox.showerror("Error", "No design to copy")
            return

        self.shared_data['design'] = self.current_design.copy()
        self.shared_data['data'] = self.current_design.copy()
        messagebox.showinfo("Success", "Design copied to Data tab. Switch to Data tab to enter responses.")
