#!/usr/bin/env python3
"""
DOE Teaching Lab - Design of Experiments for Pharmaceutical & Chemical Sciences

A comprehensive teaching tool for Design of Experiments (DOE) featuring:
- Interactive tutorials (10 modules for undergrad and graduate students)
- Design generators (Factorial, CCD, Box-Behnken)
- Statistical analysis and model fitting
- Response surface visualization
- Optimization tools

Usage:
    python main.py

Requirements:
    - Python 3.7+
    - numpy
    - pandas
    - matplotlib
    - scipy
    - tkinter (usually included with Python)
"""

import sys
import os

# Add the package directory to path
package_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, package_dir)

# Check dependencies
def check_dependencies():
    """Check if required packages are installed."""
    missing = []

    try:
        import numpy
    except ImportError:
        missing.append('numpy')

    try:
        import pandas
    except ImportError:
        missing.append('pandas')

    try:
        import matplotlib
    except ImportError:
        missing.append('matplotlib')

    try:
        import scipy
    except ImportError:
        missing.append('scipy')

    try:
        import tkinter
    except ImportError:
        missing.append('tkinter')

    if missing:
        print("Missing required packages:")
        for pkg in missing:
            print(f"  - {pkg}")
        print("\nInstall with: pip install " + " ".join(missing))
        sys.exit(1)


def main():
    """Main entry point for DOE Teaching Lab."""
    # Check dependencies first
    check_dependencies()

    # Import and run the application
    import tkinter as tk
    from gui.main_window import DOETeachingLab

    # Create main window
    root = tk.Tk()

    # Set icon if available (optional)
    try:
        # You can add an icon file later
        pass
    except:
        pass

    # Create application
    app = DOETeachingLab(root)

    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'+{x}+{y}')

    # Run the application
    root.mainloop()


if __name__ == "__main__":
    main()
