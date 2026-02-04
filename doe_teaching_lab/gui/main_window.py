"""
Main Window for DOE Teaching Lab
Contains the main application window with tabbed interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.design_tab import DesignTab
from gui.data_tab import DataTab
from gui.analysis_tab import AnalysisTab
from gui.visualization_tab import VisualizationTab
from gui.tutorial_tab import TutorialTab


class DOETeachingLab:
    """Main application window for DOE Teaching Lab."""

    def __init__(self, root):
        self.root = root
        self.root.title("DOE Teaching Lab - Design of Experiments for Pharma/Chemistry")
        self.root.geometry("1100x800")
        self.root.minsize(900, 700)

        # Shared data between tabs
        self.shared_data = {
            'design': None,  # Current design DataFrame
            'data': None,    # Data with responses
            'model': None,   # Fitted model (DOEAnalyzer instance)
            'factors': {},   # Factor definitions
        }

        # Create main container
        self.create_widgets()

        # Configure style
        self.configure_style()

    def configure_style(self):
        """Configure ttk styles for consistent appearance."""
        style = ttk.Style()

        # Configure notebook tabs
        style.configure('TNotebook.Tab', padding=[15, 8], font=('Helvetica', 10))

        # Configure frames
        style.configure('Card.TFrame', relief='solid', borderwidth=1)

        # Configure labels
        style.configure('Header.TLabel', font=('Helvetica', 12, 'bold'))
        style.configure('SubHeader.TLabel', font=('Helvetica', 10, 'bold'))

    def create_widgets(self):
        """Create all widgets for the main window."""
        # Main container frame
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = ttk.Label(
            header_frame,
            text="DOE Teaching Lab",
            font=('Helvetica', 16, 'bold')
        )
        title_label.pack(side=tk.LEFT, padx=10)

        subtitle_label = ttk.Label(
            header_frame,
            text="Design of Experiments for Pharmaceutical & Chemical Sciences",
            font=('Helvetica', 10),
            foreground='gray'
        )
        subtitle_label.pack(side=tk.LEFT, padx=10)

        # Help button
        help_btn = ttk.Button(header_frame, text="Help", command=self.show_help)
        help_btn.pack(side=tk.RIGHT, padx=5)

        # About button
        about_btn = ttk.Button(header_frame, text="About", command=self.show_about)
        about_btn.pack(side=tk.RIGHT, padx=5)

        # Create notebook (tabbed interface)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=5)

        # Create tabs
        self.tutorial_tab = TutorialTab(self.notebook, self.shared_data, self.switch_to_tab)
        self.design_tab = DesignTab(self.notebook, self.shared_data)
        self.data_tab = DataTab(self.notebook, self.shared_data)
        self.analysis_tab = AnalysisTab(self.notebook, self.shared_data)
        self.visualization_tab = VisualizationTab(self.notebook, self.shared_data)

        # Add tabs to notebook
        self.notebook.add(self.tutorial_tab.frame, text="  Tutorials  ")
        self.notebook.add(self.design_tab.frame, text="  Design  ")
        self.notebook.add(self.data_tab.frame, text="  Data  ")
        self.notebook.add(self.analysis_tab.frame, text="  Analysis  ")
        self.notebook.add(self.visualization_tab.frame, text="  Visualization  ")

        # Bind tab change event
        self.notebook.bind('<<NotebookTabChanged>>', self.on_tab_changed)

        # Status bar
        self.status_frame = ttk.Frame(main_frame)
        self.status_frame.pack(fill=tk.X, pady=(5, 0))

        self.status_var = tk.StringVar(value="Ready - Start with Tutorials or create a Design")
        self.status_label = ttk.Label(
            self.status_frame,
            textvariable=self.status_var,
            font=('Helvetica', 9),
            foreground='gray'
        )
        self.status_label.pack(side=tk.LEFT, padx=10)

    def switch_to_tab(self, tab_index: int):
        """Switch to a specific tab by index."""
        self.notebook.select(tab_index)

    def on_tab_changed(self, event):
        """Handle tab change event."""
        tab_name = self.notebook.tab(self.notebook.select(), 'text').strip()

        # Update status based on current tab
        status_messages = {
            'Tutorials': 'Learn DOE concepts with interactive lessons',
            'Design': 'Create experimental designs (Factorial, CCD, Box-Behnken)',
            'Data': 'Enter or import experimental response data',
            'Analysis': 'Fit models and analyze effects',
            'Visualization': 'Visualize response surfaces and find optimal conditions',
        }

        self.status_var.set(status_messages.get(tab_name, 'Ready'))

        # Refresh tab data if needed
        if tab_name == 'Data':
            self.data_tab.refresh_data()
        elif tab_name == 'Analysis':
            self.analysis_tab.refresh_data()
        elif tab_name == 'Visualization':
            self.visualization_tab.refresh_data()

    def show_help(self):
        """Show help dialog."""
        help_text = """DOE Teaching Lab - Help

WORKFLOW:
1. TUTORIALS: Learn DOE concepts through interactive lessons
2. DESIGN: Create an experimental design for your study
3. DATA: Enter response values from your experiments
4. ANALYSIS: Fit a model and examine effects
5. VISUALIZATION: View response surfaces and optimize

DESIGN TYPES:
- Full Factorial: Test all factor combinations
- Central Composite (CCD): For response surface modeling
- Box-Behnken: Efficient 3-level design

TIPS:
- Start with Module 1 in Tutorials if new to DOE
- Use coded variables (-1, 0, +1) for analysis
- Check R-squared to evaluate model fit
- Use contour plots to find optimal regions

For pharmaceutical applications:
- Consider QbD (Quality by Design) principles
- Document your design space
- Validate predictions with confirmation runs
"""
        messagebox.showinfo("Help", help_text)

    def show_about(self):
        """Show about dialog."""
        about_text = """DOE Teaching Lab v1.0

Design of Experiments for
Pharmaceutical & Chemical Sciences

A teaching tool for:
- Undergraduate students (Modules 1-5)
- Graduate students (Modules 6-10)

Features:
- Interactive tutorials with exercises
- Design generators (Factorial, CCD, Box-Behnken)
- Statistical analysis and model fitting
- Response surface visualization
- Optimization tools

Built with Python, Tkinter, and Matplotlib
For educational purposes
"""
        messagebox.showinfo("About DOE Teaching Lab", about_text)


def main():
    """Main entry point."""
    root = tk.Tk()
    app = DOETeachingLab(root)
    root.mainloop()


if __name__ == "__main__":
    main()
