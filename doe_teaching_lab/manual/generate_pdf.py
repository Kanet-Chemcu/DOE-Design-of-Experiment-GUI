#!/usr/bin/env python3
"""
Generate PDF Manual for DOE Teaching Lab
"""

from fpdf import FPDF
import os

class DOEManualPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        if self.page_no() > 1:
            self.set_font('Helvetica', 'I', 9)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, 'DOE Teaching Lab - User Manual', align='L')
            self.cell(0, 10, f'Page {self.page_no()}', align='R')
            self.ln(15)
            self.set_draw_color(200, 200, 200)
            self.line(10, 20, 200, 20)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

    def chapter_title(self, title, num=None):
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(0, 102, 204)
        if num:
            self.cell(0, 15, f'Chapter {num}: {title}', ln=True)
        else:
            self.cell(0, 15, title, ln=True)
        self.ln(5)
        self.set_draw_color(0, 102, 204)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(10)

    def section_title(self, title):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(0, 80, 160)
        self.cell(0, 10, title, ln=True)
        self.ln(3)

    def subsection_title(self, title):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(50, 50, 50)
        self.cell(0, 8, title, ln=True)
        self.ln(2)

    def body_text(self, text):
        self.set_font('Helvetica', '', 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, text)
        self.ln(3)

    def bullet_list(self, items):
        self.set_font('Helvetica', '', 11)
        self.set_text_color(0, 0, 0)
        for item in items:
            self.set_x(15)
            self.cell(5, 6, '-')
            self.set_x(20)
            self.multi_cell(170, 6, item)
        self.ln(3)

    def numbered_list(self, items):
        self.set_font('Helvetica', '', 11)
        self.set_text_color(0, 0, 0)
        for i, item in enumerate(items, 1):
            self.set_x(15)
            self.cell(8, 6, f'{i}.')
            self.set_x(23)
            self.multi_cell(167, 6, item)
        self.ln(3)

    def code_block(self, code):
        self.set_font('Courier', '', 10)
        self.set_fill_color(245, 245, 245)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, code, fill=True)
        self.ln(3)

    def tip_box(self, text):
        self.set_fill_color(230, 247, 255)
        self.set_draw_color(0, 102, 204)
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(0, 102, 204)
        y_start = self.get_y()
        self.cell(0, 7, '  TIP', ln=True, fill=True)
        self.set_font('Helvetica', '', 10)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, text, fill=True)
        self.ln(3)

    def table(self, headers, data, col_widths=None):
        self.set_font('Helvetica', 'B', 10)
        self.set_fill_color(0, 102, 204)
        self.set_text_color(255, 255, 255)

        if col_widths is None:
            col_widths = [190 // len(headers)] * len(headers)

        for i, header in enumerate(headers):
            self.cell(col_widths[i], 8, header, border=1, fill=True, align='C')
        self.ln()

        self.set_font('Helvetica', '', 10)
        self.set_text_color(0, 0, 0)
        self.set_fill_color(245, 245, 245)

        for row_idx, row in enumerate(data):
            fill = row_idx % 2 == 0
            for i, cell in enumerate(row):
                self.cell(col_widths[i], 7, str(cell), border=1, fill=fill, align='C')
            self.ln()
        self.ln(5)


def create_manual():
    pdf = DOEManualPDF()

    # Title Page
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 36)
    pdf.set_text_color(0, 102, 204)
    pdf.ln(50)
    pdf.cell(0, 20, 'DOE Teaching Lab', align='C', ln=True)

    pdf.set_font('Helvetica', '', 20)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 15, 'User Manual', align='C', ln=True)

    pdf.ln(10)
    pdf.set_font('Helvetica', '', 14)
    pdf.cell(0, 10, 'Design of Experiments for', align='C', ln=True)
    pdf.cell(0, 10, 'Pharmaceutical & Chemical Sciences', align='C', ln=True)

    pdf.ln(30)
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(0, 10, 'Version 1.0', align='C', ln=True)

    pdf.ln(50)
    pdf.set_font('Helvetica', 'I', 10)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(0, 10, 'Department of Pharmaceutical Sciences', align='C', ln=True)

    # Table of Contents
    pdf.add_page()
    pdf.chapter_title('Table of Contents')
    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(0, 0, 0)

    toc = [
        ('Chapter 1: Introduction', 3),
        ('Chapter 2: Installation', 4),
        ('Chapter 3: Getting Started', 6),
        ('Chapter 4: Application Tabs', 8),
        ('Chapter 5: Course Curriculum', 14),
        ('Chapter 6: Mathematical Background', 18),
        ('Chapter 7: Troubleshooting', 21),
        ('Appendix A: Quick Reference', 23),
        ('Appendix B: Glossary', 24),
    ]

    for item, page in toc:
        pdf.cell(150, 8, item)
        pdf.cell(0, 8, str(page), align='R', ln=True)

    # Chapter 1: Introduction
    pdf.add_page()
    pdf.chapter_title('Introduction', 1)

    pdf.section_title('About DOE Teaching Lab')
    pdf.body_text(
        'DOE Teaching Lab is a comprehensive graphical user interface (GUI) application '
        'designed for teaching Design of Experiments (DOE) to undergraduate and graduate '
        'students in pharmaceutical and chemical sciences. The software provides an integrated '
        'environment for learning DOE concepts, generating experimental designs, analyzing data, '
        'and optimizing processes.'
    )

    pdf.section_title('Key Features')
    pdf.bullet_list([
        'Interactive Tutorials: 10 modules covering fundamental to advanced DOE topics',
        'Design Generator: Create Full Factorial, Central Composite, and Box-Behnken designs',
        'Data Management: Enter, import, and manage experimental data',
        'Statistical Analysis: Fit linear, interaction, and quadratic models',
        'Visualization: Generate 3D surface plots, contour plots, and heatmaps',
        'Optimization: Find optimal conditions for single or multiple responses'
    ])

    pdf.section_title('Target Audience')
    pdf.bullet_list([
        'Undergraduate students learning DOE fundamentals',
        'Graduate students studying Response Surface Methodology (RSM)',
        'Pharmaceutical scientists implementing Quality by Design (QbD)',
        'Chemical engineers optimizing processes',
        'Researchers conducting systematic experiments'
    ])

    # Chapter 2: Installation
    pdf.add_page()
    pdf.chapter_title('Installation', 2)

    pdf.section_title('System Requirements')
    pdf.subsection_title('Minimum Requirements')
    pdf.bullet_list([
        'Operating System: Windows 10, macOS 10.14, or Linux',
        'Python: Version 3.7 or higher',
        'RAM: 4 GB minimum',
        'Disk Space: 500 MB',
        'Display: 1280 x 720 resolution'
    ])

    pdf.section_title('Required Python Packages')
    pdf.table(
        ['Package', 'Version', 'Purpose'],
        [
            ['NumPy', '>= 1.20', 'Numerical computations'],
            ['Pandas', '>= 1.3', 'Data handling'],
            ['Matplotlib', '>= 3.4', 'Plotting'],
            ['SciPy', '>= 1.7', 'Statistical functions'],
            ['Tkinter', 'built-in', 'GUI framework'],
        ],
        [50, 50, 90]
    )

    pdf.section_title('Installation Steps')
    pdf.numbered_list([
        'Install Python from https://www.python.org/downloads/',
        'Install dependencies: pip install numpy pandas matplotlib scipy',
        'Download DOE Teaching Lab files',
        'Run: python main.py'
    ])

    pdf.tip_box('On Windows, check "Add Python to PATH" during installation.')

    # Chapter 3: Getting Started
    pdf.add_page()
    pdf.chapter_title('Getting Started', 3)

    pdf.section_title('Launching the Application')
    pdf.body_text('To start DOE Teaching Lab, open a terminal and run:')
    pdf.code_block('cd doe_teaching_lab\npython main.py')

    pdf.section_title('Application Interface')
    pdf.body_text(
        'The main window contains five tabs:\n'
        '1. Tutorials - Interactive lessons\n'
        '2. Design - Create experimental designs\n'
        '3. Data - Enter response data\n'
        '4. Analysis - Fit models and analyze\n'
        '5. Visualization - Plots and optimization'
    )

    pdf.section_title('Recommended Workflow')
    pdf.numbered_list([
        'Learn: Start with Module 1 in Tutorials tab',
        'Design: Create an experimental design',
        'Experiment: Conduct experiments',
        'Enter Data: Input responses in Data tab',
        'Analyze: Fit model in Analysis tab',
        'Optimize: Find optimal conditions in Visualization tab'
    ])

    pdf.section_title('Quick Start Example')
    pdf.numbered_list([
        'Open the Design tab',
        'Click "Tablet Example" to load sample factors',
        'Select "Central Composite (CCD)"',
        'Click "Generate Design"',
        'Click "Copy to Data Tab"',
        'Go to Data tab, click "Load Sample Data"',
        'Go to Analysis tab, click "Fit Model"',
        'Explore Visualization tab for response surfaces'
    ])

    # Chapter 4: Application Tabs
    pdf.add_page()
    pdf.chapter_title('Application Tabs', 4)

    pdf.section_title('Tutorials Tab')
    pdf.body_text(
        'The Tutorials tab provides interactive lessons organized into 10 modules. '
        'Each module contains multiple lessons with explanations, examples, and exercises.'
    )

    pdf.table(
        ['Module', 'Topic', 'Level'],
        [
            ['1', 'Introduction to DOE', 'Undergraduate'],
            ['2', 'Full Factorial Designs (2^k)', 'Undergraduate'],
            ['3', 'Visualizing Results', 'Undergraduate'],
            ['4', 'Fractional Factorial', 'Undergraduate'],
            ['5', 'Introduction to RSM', 'Undergraduate'],
            ['6', 'Central Composite Design', 'Graduate'],
            ['7', 'Box-Behnken Designs', 'Graduate'],
            ['8', 'Model Validation', 'Graduate'],
            ['9', 'Optimization Techniques', 'Graduate'],
            ['10', 'Case Studies & QbD', 'Graduate'],
        ],
        [30, 100, 60]
    )

    pdf.add_page()
    pdf.section_title('Design Tab')
    pdf.body_text(
        'The Design tab allows you to create various experimental designs. '
        'Add factors with their low and high levels, then generate the design.'
    )

    pdf.subsection_title('Available Design Types')
    pdf.table(
        ['Design', 'Description'],
        [
            ['Full Factorial (2^k)', 'All combinations at 2 levels'],
            ['Full Factorial (3^k)', 'All combinations at 3 levels'],
            ['Fractional Factorial', 'Subset with fewer runs'],
            ['Central Composite (CCD)', 'RSM with axial points'],
            ['Box-Behnken', '3-level RSM, no corners'],
        ],
        [70, 120]
    )

    pdf.subsection_title('Adding Factors')
    pdf.numbered_list([
        'Enter factor Name (e.g., "Temperature")',
        'Enter Low level (e.g., 25)',
        'Enter High level (e.g., 40)',
        'Enter Units (e.g., "C")',
        'Click Add'
    ])

    pdf.section_title('Data Tab')
    pdf.body_text('The Data tab manages experimental response data.')

    pdf.subsection_title('Data Entry Methods')
    pdf.bullet_list([
        'Manual Entry: Double-click cells to edit',
        'Import CSV: Load from external files',
        'Sample Data: Built-in pharmaceutical examples'
    ])

    pdf.subsection_title('Sample Datasets')
    pdf.table(
        ['Dataset', 'Design', 'Factors'],
        [
            ['Tablet Dissolution', 'CCD', 'Temp, pH, Concentration'],
            ['Nanoparticle Size', 'Box-Behnken', 'Surfactant, Sonication, Drug'],
            ['Reaction Yield', 'Factorial', 'Temp, Time, Catalyst'],
        ],
        [60, 50, 80]
    )

    pdf.add_page()
    pdf.section_title('Analysis Tab')
    pdf.body_text('The Analysis tab fits regression models and examines effects.')

    pdf.subsection_title('Model Types')
    pdf.table(
        ['Model', 'Terms Included'],
        [
            ['Linear', 'Main effects only'],
            ['With Interactions', 'Main effects + 2-way interactions'],
            ['Quadratic (RSM)', 'Full second-order model'],
        ],
        [60, 130]
    )

    pdf.subsection_title('Model Statistics')
    pdf.bullet_list([
        'R-squared: Proportion of variance explained',
        'Adjusted R-squared: Adjusted for number of terms',
        'RMSE: Root mean square error',
        'Coefficient table with p-values'
    ])

    pdf.subsection_title('Effect Plots')
    pdf.bullet_list([
        'Main Effects: Effect of each factor',
        'Pareto Chart: Ranks effects by magnitude',
        'Residuals: Check model assumptions',
        'Actual vs Predicted: Model accuracy'
    ])

    pdf.section_title('Visualization Tab')
    pdf.body_text('Generate response surface plots and perform optimization.')

    pdf.subsection_title('Plot Types')
    pdf.bullet_list([
        'Surface: 3D rotatable surface plot',
        'Contour: 2D contour lines with fill',
        'Heatmap: 2D color-coded visualization'
    ])

    pdf.subsection_title('Optimization')
    pdf.numbered_list([
        'Select goal: Maximize or Minimize',
        'Click "Find Optimum"',
        'Review optimal settings and predicted response'
    ])

    # Chapter 5: Course Curriculum
    pdf.add_page()
    pdf.chapter_title('Course Curriculum', 5)

    pdf.section_title('Learning Objectives')
    pdf.body_text('Upon completing all modules, students will be able to:')
    pdf.numbered_list([
        'Explain advantages of DOE over one-factor-at-a-time',
        'Design and analyze factorial experiments',
        'Interpret main effects and interactions',
        'Apply Response Surface Methodology',
        'Select appropriate designs (CCD, Box-Behnken)',
        'Validate regression models',
        'Implement Quality by Design principles'
    ])

    pdf.section_title('Undergraduate Modules (1-5)')

    pdf.subsection_title('Module 1: Introduction to DOE')
    pdf.bullet_list([
        'What is Design of Experiments?',
        'Terminology: Factors, Levels, Response, Runs',
        'OFAT vs. Factorial approaches',
        'Pharmaceutical applications'
    ])

    pdf.subsection_title('Module 2: Full Factorial Designs')
    pdf.bullet_list([
        '2^2 and 2^3 factorial designs',
        'Calculating main effects',
        'Understanding interactions',
        'Coded vs. actual factor levels'
    ])

    pdf.subsection_title('Module 3: Visualizing Results')
    pdf.bullet_list([
        'Main effect plots',
        'Interaction plots',
        'Pareto charts',
        'Contour and surface plots'
    ])

    pdf.subsection_title('Module 4: Fractional Factorial')
    pdf.bullet_list([
        'Why use fractional designs?',
        'Resolution III, IV, and V',
        'Aliasing and confounding',
        'Screening experiments'
    ])

    pdf.subsection_title('Module 5: Introduction to RSM')
    pdf.bullet_list([
        'Purpose of Response Surface Methodology',
        'First-order vs. second-order models',
        'The quadratic model',
        'Finding the optimum'
    ])

    pdf.add_page()
    pdf.section_title('Graduate Modules (6-10)')

    pdf.subsection_title('Module 6: Central Composite Design')
    pdf.bullet_list([
        'CCD structure: factorial, axial, center points',
        'Face-centered vs. rotatable designs',
        'Choosing alpha values',
        'Practical considerations'
    ])

    pdf.subsection_title('Module 7: Box-Behnken Designs')
    pdf.bullet_list([
        'Box-Behnken structure',
        'Comparison with CCD',
        'Advantages and limitations',
        'When to choose Box-Behnken'
    ])

    pdf.subsection_title('Module 8: Model Validation')
    pdf.bullet_list([
        'R-squared and Adjusted R-squared',
        'Lack of fit test',
        'Residual analysis',
        'Confirmation experiments'
    ])

    pdf.subsection_title('Module 9: Optimization')
    pdf.bullet_list([
        'Single response optimization',
        'Multiple response optimization',
        'Desirability function approach',
        'Constrained optimization'
    ])

    pdf.subsection_title('Module 10: Case Studies & QbD')
    pdf.bullet_list([
        'Quality by Design principles',
        'Design space concept',
        'Regulatory considerations',
        'Complete case studies'
    ])

    # Chapter 6: Mathematical Background
    pdf.add_page()
    pdf.chapter_title('Mathematical Background', 6)

    pdf.section_title('The General Linear Model')
    pdf.body_text('The response y is modeled as a function of k factors:')
    pdf.code_block('y = b0 + b1*x1 + b2*x2 + ... + bk*xk + e')
    pdf.body_text('where b0 is the intercept, bi are coefficients, and e is random error.')

    pdf.section_title('The Quadratic Model (RSM)')
    pdf.body_text('For Response Surface Methodology, the second-order model is:')
    pdf.code_block('y = b0 + Sum(bi*xi) + Sum(bii*xi^2) + Sum(bij*xi*xj) + e')

    pdf.subsection_title('Two-Factor Example')
    pdf.code_block('y = b0 + b1*x1 + b2*x2 + b11*x1^2 + b22*x2^2 + b12*x1*x2')

    pdf.section_title('Coded Variables')
    pdf.body_text('Factors are coded to the range [-1, +1] using:')
    pdf.code_block('x_coded = (x_actual - x_center) / (x_range/2)')

    pdf.section_title('Effect Calculations')
    pdf.subsection_title('Main Effect')
    pdf.code_block('Effect_A = Mean(y at A+) - Mean(y at A-)')

    pdf.subsection_title('Interaction Effect')
    pdf.code_block('Effect_AB = 0.5 * [(Effect_A at B+) - (Effect_A at B-)]')

    pdf.section_title('Model Statistics')
    pdf.subsection_title('R-squared')
    pdf.code_block('R^2 = 1 - (SS_residual / SS_total)')

    pdf.subsection_title('Adjusted R-squared')
    pdf.code_block('R^2_adj = 1 - [SS_residual/(n-p)] / [SS_total/(n-1)]')

    pdf.section_title('Number of Runs')
    pdf.table(
        ['Design', 'Formula', 'k=2', 'k=3'],
        [
            ['Full Factorial', '2^k', '4', '8'],
            ['CCD', '2^k + 2k + n0', '11', '17'],
            ['Box-Behnken', 'varies', '-', '15'],
        ],
        [55, 55, 40, 40]
    )

    pdf.section_title('CCD Alpha Values')
    pdf.body_text('For rotatability: alpha = (2^k)^(1/4)')
    pdf.table(
        ['Factors (k)', 'Alpha'],
        [
            ['2', '1.414'],
            ['3', '1.682'],
            ['4', '2.000'],
            ['5', '2.378'],
        ],
        [95, 95]
    )

    # Chapter 7: Troubleshooting
    pdf.add_page()
    pdf.chapter_title('Troubleshooting', 7)

    pdf.section_title('Common Issues')

    pdf.subsection_title('Application Won\'t Start')
    pdf.body_text('Symptom: Error message when running python main.py')
    pdf.body_text('Solutions:')
    pdf.numbered_list([
        'Verify Python version: python --version (must be 3.7+)',
        'Install packages: pip install numpy pandas matplotlib scipy',
        'Check you\'re in the correct directory'
    ])

    pdf.subsection_title('"No Data Available" Error')
    pdf.body_text('Cause: Attempting to analyze before loading data')
    pdf.body_text('Solution: Go to Data tab first and load or enter data.')

    pdf.subsection_title('"Fit a Model First" Error')
    pdf.body_text('Cause: Attempting visualization before model fitting')
    pdf.body_text('Solution: Go to Analysis tab and click "Fit Model" first.')

    pdf.subsection_title('Box-Behnken Error')
    pdf.body_text('Message: "Box-Behnken requires at least 3 factors"')
    pdf.body_text('Solution: Use CCD or factorial for 2 factors.')

    pdf.section_title('Frequently Asked Questions')

    pdf.subsection_title('How many center points should I use?')
    pdf.body_text('3-5 center points are recommended for most designs.')

    pdf.subsection_title('When should I use CCD vs. Box-Behnken?')
    pdf.bullet_list([
        'Use CCD: Need corner points, want rotatability, have 2 factors',
        'Use Box-Behnken: Avoid extremes, want fewer runs'
    ])

    pdf.subsection_title('How do I interpret p-values?')
    pdf.bullet_list([
        'p < 0.05: Statistically significant',
        'p < 0.01: Highly significant',
        'p > 0.05: May not be significant'
    ])

    pdf.subsection_title('What is a good R-squared?')
    pdf.bullet_list([
        'R^2 > 0.9: Excellent fit',
        'R^2 = 0.7-0.9: Good fit',
        'R^2 < 0.7: May need more terms'
    ])

    # Appendix A: Quick Reference
    pdf.add_page()
    pdf.chapter_title('Appendix A: Quick Reference')

    pdf.section_title('Design Selection Guide')
    pdf.table(
        ['Objective', 'Design'],
        [
            ['Screen many factors', 'Fractional Factorial'],
            ['Study 2-4 factors', 'Full Factorial'],
            ['Optimize with curvature', 'CCD or Box-Behnken'],
            ['Avoid extreme conditions', 'Box-Behnken'],
        ],
        [95, 95]
    )

    pdf.section_title('Model Selection Guide')
    pdf.table(
        ['Model', 'When to Use'],
        [
            ['Linear', 'Screening, no curvature'],
            ['Interaction', 'Suspected interactions'],
            ['Quadratic', 'Optimization, RSM designs'],
        ],
        [60, 130]
    )

    # Appendix B: Glossary
    pdf.add_page()
    pdf.chapter_title('Appendix B: Glossary')

    glossary = [
        ('ANOVA', 'Analysis of Variance'),
        ('CCD', 'Central Composite Design'),
        ('Coded Variable', 'Factor scaled to [-1, +1] range'),
        ('DOE', 'Design of Experiments'),
        ('Factor', 'Independent variable in an experiment'),
        ('Interaction', 'Combined effect of two or more factors'),
        ('Level', 'Specific value of a factor'),
        ('Main Effect', 'Average effect of a single factor'),
        ('QbD', 'Quality by Design'),
        ('Resolution', 'Measure of aliasing in fractional designs'),
        ('Response', 'Dependent variable (output)'),
        ('RSM', 'Response Surface Methodology'),
        ('Run', 'Single experimental condition'),
    ]

    pdf.set_font('Helvetica', '', 11)
    for term, definition in glossary:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.cell(50, 7, term)
        pdf.set_font('Helvetica', '', 11)
        pdf.cell(0, 7, definition, ln=True)

    # References
    pdf.add_page()
    pdf.chapter_title('References')

    pdf.set_font('Helvetica', '', 11)
    references = [
        '1. Box, G.E.P., Hunter, J.S., & Hunter, W.G. (2005). Statistics for Experimenters. Wiley.',
        '2. Montgomery, D.C. (2017). Design and Analysis of Experiments. Wiley.',
        '3. Myers, R.H., Montgomery, D.C., & Anderson-Cook, C.M. (2016). Response Surface Methodology. Wiley.',
        '4. ICH Q8(R2). (2009). Pharmaceutical Development.',
        '5. ICH Q9. (2005). Quality Risk Management.',
        '6. ICH Q10. (2008). Pharmaceutical Quality System.',
    ]

    for ref in references:
        pdf.multi_cell(0, 7, ref)
        pdf.ln(2)

    # Save PDF
    output_path = os.path.join(os.path.dirname(__file__), 'DOE_Teaching_Lab_Manual.pdf')
    pdf.output(output_path)
    print(f'PDF saved to: {output_path}')
    return output_path


if __name__ == '__main__':
    create_manual()
