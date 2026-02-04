# DOE Teaching Lab

A comprehensive GUI application for teaching Design of Experiments (DOE) to undergraduate and graduate students in Pharmaceutical and Chemical Sciences.

## Features

- **Interactive Tutorials**: 10 modules covering DOE fundamentals to advanced optimization
- **Design Generator**: Create Full Factorial, Central Composite (CCD), and Box-Behnken designs
- **Data Management**: Enter experimental data manually, import CSV, or load sample datasets
- **Statistical Analysis**: Fit linear, interaction, and quadratic (RSM) models
- **Visualization**: 3D surface plots, contour plots, and heatmaps
- **Optimization**: Find optimal conditions with single or multiple response optimization

## Screenshots

```
┌──────────────────────────────────────────────────────────────────────┐
│  DOE Teaching Lab - Design of Experiments for Pharma/Chemistry       │
├──────────────────────────────────────────────────────────────────────┤
│  [Tutorials] [Design] [Data] [Analysis] [Visualization]              │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│                     Interactive Content Area                         │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

## Requirements

- Python 3.7+
- NumPy
- Pandas
- Matplotlib
- SciPy
- Tkinter (usually included with Python)

## Installation

1. Clone or download this repository

2. Install dependencies:
   ```bash
   pip install numpy pandas matplotlib scipy
   ```

3. Run the application:
   ```bash
   cd doe_teaching_lab
   python main.py
   ```

## Application Tabs

### 1. Tutorials Tab
Interactive lessons organized into 10 modules:

| Module | Topic | Level |
|--------|-------|-------|
| 1 | Introduction to DOE | Undergraduate |
| 2 | Full Factorial Designs (2^k) | Undergraduate |
| 3 | Visualizing and Interpreting Results | Undergraduate |
| 4 | Fractional Factorial Designs | Undergraduate |
| 5 | Introduction to RSM | Undergraduate |
| 6 | Central Composite Design (CCD) | Graduate |
| 7 | Box-Behnken Designs | Graduate |
| 8 | Model Building and Validation | Graduate |
| 9 | Optimization Techniques | Graduate |
| 10 | Case Studies & Quality by Design | Graduate |

Each module includes:
- Conceptual explanations
- Worked examples with pharmaceutical applications
- Hands-on exercises

### 2. Design Tab
Create experimental designs with customizable factors:

**Supported Design Types:**
- Full Factorial (2^k and 3^k)
- Fractional Factorial
- Central Composite Design (CCD)
- Box-Behnken Design

**Features:**
- Add/remove factors with name, low/high levels, and units
- Specify center points and randomization
- Quick-load pharmaceutical examples (Tablet, Nanoparticle)
- Export designs to CSV

### 3. Data Tab
Manage experimental response data:

- Manual data entry with editable cells
- Import from CSV files
- Built-in sample datasets:
  - Tablet Dissolution (CCD design)
  - Nanoparticle Size (Box-Behnken design)
  - Reaction Yield (Factorial design)
- Summary statistics display
- Data validation

### 4. Analysis Tab
Fit and evaluate regression models:

**Model Types:**
- Linear (main effects only)
- With Interactions (main effects + 2-way interactions)
- Quadratic/RSM (full second-order model)

**Output:**
- Model equation display
- R², Adjusted R², RMSE statistics
- Coefficient table with p-values
- Effect plots:
  - Main Effects Plot
  - Pareto Chart
  - Residuals vs Predicted
  - Actual vs Predicted

### 5. Visualization Tab
Generate response surface visualizations:

**Plot Types:**
- 3D Surface Plot (rotatable)
- 2D Contour Plot
- Heatmap

**Optimization Features:**
- Find maximum or minimum conditions
- Predict response at specific factor values
- Visual marking of optimal point on plots

## Sample Datasets

### Tablet Dissolution
- Design: Central Composite (CCD)
- Factors: Temperature (°C), pH, Concentration (mg/mL)
- Response: Dissolution rate (%)

### Nanoparticle Size
- Design: Box-Behnken
- Factors: Surfactant (%), Sonication time (min), Drug loading (mg)
- Response: Particle size (nm)

### Reaction Yield
- Design: 2³ Factorial
- Factors: Temperature (°C), Time (min), Catalyst (%)
- Response: Yield (%)

## Quick Start Guide

1. **Learn the basics**: Start with Module 1 in the Tutorials tab
2. **Create a design**: Go to Design tab, add factors, generate design
3. **Enter data**: Copy design to Data tab, enter response values
4. **Analyze**: Fit a model in Analysis tab, check R² and effects
5. **Optimize**: Use Visualization tab to find optimal conditions

## Workflow Example

```
Tutorials → Design → Data → Analysis → Visualization
    │          │        │        │            │
    │          │        │        │            └─ Find optimum
    │          │        │        └─ Fit quadratic model
    │          │        └─ Enter experimental responses
    │          └─ Generate CCD for 3 factors
    └─ Learn about Response Surface Methodology
```

## Mathematical Background

### The Quadratic Model (RSM)
For 2 factors (x₁, x₂):

```
y = β₀ + β₁x₁ + β₂x₂ + β₁₁x₁² + β₂₂x₂² + β₁₂x₁x₂
```

Where:
- β₀ = Intercept (response at center)
- β₁, β₂ = Linear effects
- β₁₁, β₂₂ = Quadratic (curvature) effects
- β₁₂ = Interaction effect

### Design Comparison

| Design | Factors | Runs (k=3) | Quadratic | Corner Points |
|--------|---------|------------|-----------|---------------|
| Full Factorial | 2+ | 2^k = 8 | No | Yes |
| CCD | 2+ | 2^k + 2k + n₀ = 17 | Yes | Yes |
| Box-Behnken | 3+ | 15 | Yes | No |

## Keyboard Shortcuts

- `Enter` in equation field: Generate plot
- Double-click in data table: Edit cell

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Application won't start | Check Python version (3.7+) and dependencies |
| "No data available" error | Load data in Data tab first |
| "Fit a model first" error | Go to Analysis tab and click "Fit Model" |
| Plot looks wrong | Check factor ranges and hold values |
| Optimization fails | Ensure model has been fitted with valid data |

## Building Standalone Executable

To create a standalone application:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "DOE_Teaching_Lab" main.py
```

The executable will be in the `dist/` folder.

**Note:** Build on the target platform (Windows for .exe, macOS for .app).

## File Structure

```
doe_teaching_lab/
├── main.py                 # Application entry point
├── README.md               # This file
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Main window with tabs
│   ├── tutorial_tab.py     # Interactive tutorials
│   ├── design_tab.py       # Design generator
│   ├── data_tab.py         # Data input/management
│   ├── analysis_tab.py     # Model fitting
│   └── visualization_tab.py # Plots and optimization
├── core/
│   ├── __init__.py
│   ├── designs.py          # DOE design algorithms
│   └── analysis.py         # Statistical analysis
├── tutorials/
│   ├── __init__.py
│   └── lesson_data.py      # Course content (10 modules)
└── data/
    └── sample_datasets/    # Example data files
```

## References

- Box, G.E.P., Hunter, J.S., & Hunter, W.G. (2005). Statistics for Experimenters
- Montgomery, D.C. (2017). Design and Analysis of Experiments
- ICH Q8(R2): Pharmaceutical Development (Quality by Design)

## License

MIT License - Free for educational and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Author

Created for pharmaceutical and chemical sciences education.

---

**Happy Experimenting!** 🧪
