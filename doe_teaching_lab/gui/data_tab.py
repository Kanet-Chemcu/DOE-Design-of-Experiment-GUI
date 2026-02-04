"""
Data Input Tab for DOE Teaching Lab
Allows users to enter experimental response data
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import numpy as np


class DataTab:
    """Data Input tab for entering experimental responses."""

    def __init__(self, parent, shared_data):
        self.parent = parent
        self.shared_data = shared_data
        self.frame = ttk.Frame(parent, padding="10")

        self.data = None
        self.create_widgets()

    def create_widgets(self):
        """Create all widgets for the Data tab."""
        # Top controls
        control_frame = ttk.Frame(self.frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(control_frame, text="Import CSV",
                  command=self.import_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Load Sample Data",
                  command=self.load_sample_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Clear All",
                  command=self.clear_data).pack(side=tk.LEFT, padx=5)

        # Sample data dropdown
        ttk.Label(control_frame, text="Sample:").pack(side=tk.LEFT, padx=(20, 5))
        self.sample_var = tk.StringVar(value="Tablet Dissolution")
        samples = ["Tablet Dissolution", "Nanoparticle Size", "Reaction Yield"]
        ttk.Combobox(control_frame, textvariable=self.sample_var,
                    values=samples, state="readonly", width=20).pack(side=tk.LEFT)

        # Data table frame
        table_frame = ttk.LabelFrame(self.frame, text="Experimental Data", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Create treeview for data
        tree_container = ttk.Frame(table_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)

        self.data_tree = ttk.Treeview(tree_container, show='headings', height=15)
        self.data_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbars
        y_scroll = ttk.Scrollbar(tree_container, orient=tk.VERTICAL,
                                 command=self.data_tree.yview)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.data_tree.configure(yscrollcommand=y_scroll.set)

        # Bind double-click to edit
        self.data_tree.bind('<Double-1>', self.on_double_click)

        # Response entry frame
        entry_frame = ttk.Frame(table_frame)
        entry_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(entry_frame, text="Edit Response:").pack(side=tk.LEFT)
        ttk.Label(entry_frame, text="Run #:").pack(side=tk.LEFT, padx=(10, 2))

        self.run_var = tk.StringVar()
        self.run_entry = ttk.Entry(entry_frame, textvariable=self.run_var, width=5)
        self.run_entry.pack(side=tk.LEFT)

        ttk.Label(entry_frame, text="Value:").pack(side=tk.LEFT, padx=(10, 2))
        self.response_var = tk.StringVar()
        self.response_entry = ttk.Entry(entry_frame, textvariable=self.response_var, width=10)
        self.response_entry.pack(side=tk.LEFT)

        ttk.Button(entry_frame, text="Update",
                  command=self.update_response).pack(side=tk.LEFT, padx=10)

        # Statistics frame
        stats_frame = ttk.LabelFrame(self.frame, text="Summary Statistics", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 10))

        self.stats_var = tk.StringVar(value="No data loaded")
        ttk.Label(stats_frame, textvariable=self.stats_var,
                 font=('Courier', 10)).pack(anchor=tk.W)

        # Response selection
        response_frame = ttk.Frame(self.frame)
        response_frame.pack(fill=tk.X)

        ttk.Label(response_frame, text="Response Variable:").pack(side=tk.LEFT)
        self.response_col_var = tk.StringVar(value="Response")
        self.response_combo = ttk.Combobox(
            response_frame,
            textvariable=self.response_col_var,
            state="readonly",
            width=20
        )
        self.response_combo.pack(side=tk.LEFT, padx=5)

        ttk.Button(response_frame, text="Proceed to Analysis",
                  command=self.proceed_to_analysis).pack(side=tk.RIGHT)

    def refresh_data(self):
        """Refresh data display from shared data."""
        if self.shared_data.get('data') is not None:
            self.data = self.shared_data['data'].copy()
            self.display_data()

    def display_data(self):
        """Display data in the treeview."""
        if self.data is None:
            return

        # Clear existing
        self.data_tree.delete(*self.data_tree.get_children())

        # Get columns to display (exclude coded columns)
        display_cols = [col for col in self.data.columns
                       if not col.endswith('_coded') and col != 'Point_Type']

        self.data_tree['columns'] = display_cols
        for col in display_cols:
            self.data_tree.heading(col, text=col)
            width = 100 if col != 'Run' else 50
            self.data_tree.column(col, width=width)

        # Add data rows
        for idx, row in self.data.iterrows():
            values = []
            for col in display_cols:
                val = row[col]
                if pd.isna(val):
                    values.append("")
                elif isinstance(val, float):
                    values.append(f"{val:.3f}")
                else:
                    values.append(str(val))
            self.data_tree.insert('', 'end', iid=str(idx), values=values)

        # Update response column dropdown
        numeric_cols = [col for col in display_cols
                       if col not in ['Run'] and self.data[col].dtype in ['float64', 'int64']]
        self.response_combo['values'] = numeric_cols
        if 'Response' in numeric_cols:
            self.response_col_var.set('Response')
        elif numeric_cols:
            self.response_col_var.set(numeric_cols[-1])

        # Update statistics
        self.update_statistics()

    def update_statistics(self):
        """Update summary statistics display."""
        if self.data is None:
            self.stats_var.set("No data loaded")
            return

        response_col = self.response_col_var.get()
        if response_col not in self.data.columns:
            self.stats_var.set("Select a response variable")
            return

        response = self.data[response_col].dropna()

        if len(response) == 0:
            self.stats_var.set("No response data entered yet")
            return

        stats_text = (
            f"n = {len(response):d}    "
            f"Mean = {response.mean():.3f}    "
            f"Std = {response.std():.3f}    "
            f"Min = {response.min():.3f}    "
            f"Max = {response.max():.3f}"
        )
        self.stats_var.set(stats_text)

    def on_double_click(self, event):
        """Handle double-click to edit response."""
        item = self.data_tree.selection()
        if not item:
            return

        item = item[0]
        values = self.data_tree.item(item)['values']

        # Get run number (first column)
        self.run_var.set(str(values[0]))
        self.response_entry.focus()

    def update_response(self):
        """Update response value for a run."""
        try:
            run_num = int(self.run_var.get())
            response_val = float(self.response_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")
            return

        if self.data is None:
            messagebox.showerror("Error", "No data loaded")
            return

        # Find and update the row
        mask = self.data['Run'] == run_num
        if not mask.any():
            messagebox.showerror("Error", f"Run {run_num} not found")
            return

        response_col = self.response_col_var.get()
        self.data.loc[mask, response_col] = response_val

        # Update shared data
        self.shared_data['data'] = self.data.copy()

        # Refresh display
        self.display_data()

        # Clear inputs
        self.run_var.set("")
        self.response_var.set("")

    def import_csv(self):
        """Import data from CSV file."""
        filename = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Import Data"
        )

        if filename:
            try:
                self.data = pd.read_csv(filename)
                self.shared_data['data'] = self.data.copy()
                self.display_data()
                messagebox.showinfo("Success", f"Loaded {len(self.data)} rows from {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")

    def load_sample_data(self):
        """Load sample dataset for demonstration."""
        sample_name = self.sample_var.get()

        if sample_name == "Tablet Dissolution":
            # CCD design for tablet dissolution
            self.data = pd.DataFrame({
                'Run': range(1, 18),
                'Temperature': [25, 40, 25, 40, 25, 40, 25, 40, 20.8, 44.2, 32.5, 32.5, 32.5, 32.5, 32.5, 32.5, 32.5],
                'pH': [5, 5, 7, 7, 5, 5, 7, 7, 6, 6, 4.3, 7.7, 6, 6, 6, 6, 6],
                'Concentration': [1, 1, 1, 1, 5, 5, 5, 5, 3, 3, 3, 3, 0.6, 5.4, 3, 3, 3],
                'Response': [45.2, 62.8, 51.4, 68.1, 52.3, 71.5, 58.9, 78.2, 48.6, 75.3, 44.1, 65.8, 49.2, 72.4, 63.5, 64.1, 62.8]
            })

        elif sample_name == "Nanoparticle Size":
            # Box-Behnken design for nanoparticle
            self.data = pd.DataFrame({
                'Run': range(1, 16),
                'Surfactant': [0.5, 2.0, 0.5, 2.0, 0.5, 2.0, 0.5, 2.0, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25],
                'Sonication': [5, 5, 15, 15, 10, 10, 10, 10, 5, 15, 5, 15, 10, 10, 10],
                'DrugLoad': [12.5, 12.5, 12.5, 12.5, 5, 5, 20, 20, 5, 5, 20, 20, 12.5, 12.5, 12.5],
                'Response': [245, 189, 198, 156, 267, 201, 312, 245, 234, 187, 289, 223, 178, 182, 176]
            })

        elif sample_name == "Reaction Yield":
            # 2^3 factorial for chemical reaction
            self.data = pd.DataFrame({
                'Run': range(1, 12),
                'Temperature': [60, 80, 60, 80, 60, 80, 60, 80, 70, 70, 70],
                'Time': [30, 30, 60, 60, 30, 30, 60, 60, 45, 45, 45],
                'Catalyst': [1, 1, 1, 1, 3, 3, 3, 3, 2, 2, 2],
                'Response': [65.2, 72.8, 71.4, 82.1, 68.3, 78.5, 76.9, 89.2, 75.5, 76.1, 74.8]
            })

        self.shared_data['data'] = self.data.copy()
        self.display_data()
        messagebox.showinfo("Success", f"Loaded '{sample_name}' sample data")

    def clear_data(self):
        """Clear all data."""
        if messagebox.askyesno("Confirm", "Clear all data?"):
            self.data = None
            self.shared_data['data'] = None
            self.data_tree.delete(*self.data_tree.get_children())
            self.stats_var.set("No data loaded")

    def proceed_to_analysis(self):
        """Validate and proceed to analysis."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded")
            return

        response_col = self.response_col_var.get()
        if response_col not in self.data.columns:
            messagebox.showerror("Error", "Please select a response variable")
            return

        # Check for missing responses
        missing = self.data[response_col].isna().sum()
        if missing > 0:
            if not messagebox.askyesno("Warning",
                f"{missing} response values are missing. Continue anyway?"):
                return

        # Update shared data
        self.shared_data['data'] = self.data.copy()
        self.shared_data['response_col'] = response_col

        messagebox.showinfo("Ready", "Data validated. Switch to Analysis tab.")
