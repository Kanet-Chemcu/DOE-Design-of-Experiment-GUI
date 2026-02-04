"""
Tutorial Content for DOE Teaching Lab
Lesson text, examples, and exercises for each module
"""

MODULES = {
    1: {
        "title": "Introduction to DOE",
        "level": "Undergraduate",
        "lessons": [
            {
                "title": "What is Design of Experiments?",
                "content": """
Design of Experiments (DOE) is a systematic method for determining
the relationship between factors (inputs) affecting a process and
the output (response) of that process.

KEY CONCEPTS:
- Factor: A variable you can control (e.g., temperature, pH)
- Level: Specific value of a factor (e.g., 25°C, 40°C)
- Response: What you measure (e.g., yield, dissolution rate)
- Run: One experimental condition

WHY USE DOE?
1. Efficiently explore multiple factors simultaneously
2. Identify important factors and interactions
3. Build predictive models
4. Optimize processes with fewer experiments

PHARMACEUTICAL APPLICATIONS:
- Drug formulation optimization
- Process parameter selection
- Quality by Design (QbD)
- Stability studies
"""
            },
            {
                "title": "OFAT vs Factorial Design",
                "content": """
ONE-FACTOR-AT-A-TIME (OFAT):
Traditional approach - change one factor while holding others constant.

Problems with OFAT:
- Cannot detect interactions between factors
- Requires many experiments
- May miss the true optimum

FACTORIAL DESIGN:
Test all combinations of factor levels simultaneously.

Example: 2 factors (Temperature, pH) at 2 levels each

OFAT approach (5+ experiments):
  Vary Temp at fixed pH, then vary pH at best Temp

Factorial approach (4 experiments):
  Run | Temp | pH  | Response
   1  | Low  | Low |   45.2
   2  | High | Low |   62.8
   3  | Low  | High|   51.4
   4  | High | High|   78.2  <-- Best!

With factorial design, we can detect if Temperature and pH
work together (interaction) to affect the response!
"""
            },
            {
                "title": "Exercise: Plan Your First Experiment",
                "content": """
EXERCISE: Tablet Dissolution Study

You want to optimize tablet dissolution rate. You suspect these
factors are important:

1. Temperature (25°C or 40°C)
2. pH of dissolution medium (5 or 7)

Questions to answer:
a) How many factors do you have?
b) How many levels for each factor?
c) How many runs would OFAT require?
d) How many runs does a 2² factorial need?

ANSWERS:
a) 2 factors
b) 2 levels each
c) OFAT: ~5+ experiments (2 for Temp + 2 for pH + center)
d) Factorial: 4 experiments (2² = 4)

TRY IT: Go to the Design tab and create a 2² factorial design
with Temperature (25-40) and pH (5-7).
"""
            }
        ]
    },

    2: {
        "title": "Full Factorial Designs (2^k)",
        "level": "Undergraduate",
        "lessons": [
            {
                "title": "Understanding 2² Factorial Design",
                "content": """
2² FACTORIAL DESIGN

Two factors, each at two levels (Low: -1, High: +1)
Total runs = 2² = 4

Design Matrix (Coded):
  Run | X₁  | X₂
   1  | -1  | -1
   2  | +1  | -1
   3  | -1  | +1
   4  | +1  | +1

Example: Tablet Formulation
  Factor 1 (X₁): Temperature - Low=25°C, High=40°C
  Factor 2 (X₂): pH - Low=5, High=7

Actual Design:
  Run | Temp | pH  | Dissolution
   1  |  25  |  5  |   45.2%
   2  |  40  |  5  |   62.8%
   3  |  25  |  7  |   51.4%
   4  |  40  |  7  |   78.2%

This design allows us to calculate:
- Main effect of Temperature
- Main effect of pH
- Temperature × pH interaction
"""
            },
            {
                "title": "Calculating Main Effects",
                "content": """
MAIN EFFECTS

The main effect of a factor is the average change in response
when the factor goes from low to high level.

Using our tablet dissolution example:

MAIN EFFECT OF TEMPERATURE:
  Effect = (Average at High) - (Average at Low)

  At High Temp (40°C): (62.8 + 78.2)/2 = 70.5%
  At Low Temp (25°C):  (45.2 + 51.4)/2 = 48.3%

  Effect of Temperature = 70.5 - 48.3 = 22.2%

  Interpretation: Increasing temperature from 25°C to 40°C
  increases dissolution by 22.2% on average.

MAIN EFFECT OF pH:
  At High pH (7): (51.4 + 78.2)/2 = 64.8%
  At Low pH (5):  (45.2 + 62.8)/2 = 54.0%

  Effect of pH = 64.8 - 54.0 = 10.8%

  Interpretation: Increasing pH from 5 to 7 increases
  dissolution by 10.8% on average.
"""
            },
            {
                "title": "Understanding Interactions",
                "content": """
INTERACTION EFFECTS

An interaction occurs when the effect of one factor depends
on the level of another factor.

CALCULATING THE INTERACTION:

  Effect of Temp at Low pH:  62.8 - 45.2 = 17.6%
  Effect of Temp at High pH: 78.2 - 51.4 = 26.8%

  These effects are DIFFERENT! This means Temperature and pH
  interact.

  Interaction = (26.8 - 17.6)/2 = 4.6%

INTERPRETING INTERACTIONS:

  Positive interaction: Factors work together synergistically
  Negative interaction: Factors partially cancel each other

  In our example: Temperature has a LARGER effect at high pH.
  The factors work together - high temp + high pH gives the
  best dissolution (78.2%).

INTERACTION PLOT:
  If lines are parallel → No interaction
  If lines cross or diverge → Interaction present
"""
            },
            {
                "title": "Exercise: Analyze a 2² Design",
                "content": """
EXERCISE: Reaction Yield Study

A chemist tested two factors affecting reaction yield:
  - Catalyst amount: 1% (Low) vs 3% (High)
  - Reaction time: 30 min (Low) vs 60 min (High)

Results:
  Run | Catalyst | Time | Yield
   1  |    1%    |  30  |  65%
   2  |    3%    |  30  |  72%
   3  |    1%    |  60  |  70%
   4  |    3%    |  60  |  85%

Calculate:
a) Main effect of Catalyst
b) Main effect of Time
c) Catalyst × Time interaction
d) Which run gives the highest yield?

ANSWERS:
a) Catalyst effect = ((72+85)/2) - ((65+70)/2) = 78.5 - 67.5 = 11%
b) Time effect = ((70+85)/2) - ((65+72)/2) = 77.5 - 68.5 = 9%
c) Interaction = ((85-70) - (72-65))/2 = (15-7)/2 = 4%
d) Run 4 (3% catalyst, 60 min) gives 85% yield

TRY IT: Go to Data tab, load 'Reaction Yield' sample data,
then fit a model in Analysis tab.
"""
            }
        ]
    },

    3: {
        "title": "Visualizing Results",
        "level": "Undergraduate",
        "lessons": [
            {
                "title": "Main Effect Plots",
                "content": """
MAIN EFFECT PLOTS

A main effect plot shows how the response changes as a factor
moves from low to high level.

Reading Main Effect Plots:
- Steep slope = Large effect (important factor)
- Flat line = Small effect (less important factor)
- Positive slope = Response increases with factor
- Negative slope = Response decreases with factor

Example interpretation:
  If Temperature line goes steeply upward:
  "Higher temperature significantly increases dissolution"

  If pH line is relatively flat:
  "pH has minimal effect on dissolution"

Use main effect plots to quickly identify which factors
matter most for your response.
"""
            },
            {
                "title": "Interaction Plots",
                "content": """
INTERACTION PLOTS

An interaction plot shows lines for one factor at different
levels of another factor.

INTERPRETING THE PLOT:

Parallel Lines → NO INTERACTION
  The effect of Factor A is the same regardless of Factor B.

Crossing Lines → STRONG INTERACTION
  The effect of Factor A reverses depending on Factor B.

Diverging Lines → MODERATE INTERACTION
  The effect of Factor A is larger at one level of Factor B.

PHARMACEUTICAL EXAMPLE:

Drug Release Study:
  - Factor A: Polymer type (HPMC vs EC)
  - Factor B: Drug loading (10% vs 30%)

If lines cross:
  HPMC releases faster at low loading
  EC releases faster at high loading
  → You MUST consider both factors together!

This is why DOE is better than OFAT - it reveals interactions!
"""
            },
            {
                "title": "Contour and Surface Plots",
                "content": """
CONTOUR AND SURFACE PLOTS

These visualizations show the response across the entire
experimental region.

CONTOUR PLOT:
- 2D top-down view
- Lines connect points of equal response
- Like a topographic map
- Good for finding optimal regions

SURFACE PLOT:
- 3D visualization
- Height represents the response
- Good for understanding the overall shape
- Can see maxima, minima, saddle points

READING CONTOUR PLOTS:
- Closely spaced lines = steep change (sensitive area)
- Widely spaced lines = gradual change
- Closed contours = peak or valley
- Find the "bulls-eye" for the optimum!

PHARMACEUTICAL APPLICATION:
Use contour plots to identify the "design space" - the region
where your product meets all specifications. This is key for
Quality by Design (QbD) submissions.
"""
            }
        ]
    },

    4: {
        "title": "Fractional Factorial Designs",
        "level": "Undergraduate",
        "lessons": [
            {
                "title": "Why Use Fractional Factorials?",
                "content": """
THE PROBLEM WITH FULL FACTORIALS

As factors increase, runs grow exponentially:
  2 factors: 2² = 4 runs
  3 factors: 2³ = 8 runs
  4 factors: 2⁴ = 16 runs
  5 factors: 2⁵ = 32 runs
  6 factors: 2⁶ = 64 runs
  7 factors: 2⁷ = 128 runs!

For screening many factors, this becomes impractical.

THE SOLUTION: FRACTIONAL FACTORIAL
Run only a carefully selected FRACTION of the full design.

  Full 2⁵ = 32 runs → Half fraction 2⁵⁻¹ = 16 runs
  Full 2⁷ = 128 runs → 1/8 fraction 2⁷⁻³ = 16 runs

Trade-off: You lose ability to estimate some effects
independently (aliasing), but you save many experiments.
"""
            },
            {
                "title": "Resolution and Aliasing",
                "content": """
DESIGN RESOLUTION

Resolution tells you what effects are confounded (aliased).

RESOLUTION III:
  - Main effects aliased with 2-way interactions
  - Use for screening only
  - Example: 2³⁻¹ (4 runs for 3 factors)

RESOLUTION IV:
  - Main effects clear of 2-way interactions
  - 2-way interactions aliased with each other
  - Good for screening
  - Example: 2⁴⁻¹ (8 runs for 4 factors)

RESOLUTION V:
  - Main effects and 2-way interactions clear
  - Only higher-order interactions aliased
  - Excellent for most studies
  - Example: 2⁵⁻¹ (16 runs for 5 factors)

RULE OF THUMB:
  Resolution III: Brave screening
  Resolution IV: Safe screening
  Resolution V: Can estimate interactions
"""
            }
        ]
    },

    5: {
        "title": "Introduction to RSM",
        "level": "Undergraduate",
        "lessons": [
            {
                "title": "What is Response Surface Methodology?",
                "content": """
RESPONSE SURFACE METHODOLOGY (RSM)

RSM is used to:
1. Find optimal operating conditions
2. Model curvature in the response
3. Explore the design space

FROM SCREENING TO OPTIMIZATION:

  Screening (Factorial): Find important factors
     ↓
  Path of Steepest Ascent: Move toward optimum
     ↓
  RSM (CCD/Box-Behnken): Model the optimum region

THE QUADRATIC MODEL:

For 2 factors (x₁, x₂):

y = β₀ + β₁x₁ + β₂x₂ + β₁₁x₁² + β₂₂x₂² + β₁₂x₁x₂

  β₀ = Intercept (response at center)
  β₁, β₂ = Linear effects
  β₁₁, β₂₂ = Quadratic (curvature) effects
  β₁₂ = Interaction effect

This model can capture:
- Maximum (peak)
- Minimum (valley)
- Saddle point (minimax)
"""
            },
            {
                "title": "Finding the Optimum",
                "content": """
FINDING THE OPTIMAL CONDITIONS

Once you fit the quadratic model, you can find the
stationary point (where the slope is zero).

TYPES OF OPTIMA:

MAXIMUM (Peak):
  - Both quadratic terms negative
  - Response decreases in all directions from center
  - Great for maximizing yield!

MINIMUM (Valley):
  - Both quadratic terms positive
  - Response increases in all directions
  - Good for minimizing impurities!

SADDLE POINT:
  - Quadratic terms have opposite signs
  - Maximum in one direction, minimum in another
  - Need to explore along the "ridge"

PRACTICAL TIP:
Always verify the optimum with confirmation experiments!
The model is an approximation - real experiments confirm
whether predictions are accurate.
"""
            }
        ]
    },

    6: {
        "title": "Central Composite Design",
        "level": "Graduate",
        "lessons": [
            {
                "title": "CCD Structure",
                "content": """
CENTRAL COMPOSITE DESIGN (CCD)

CCD is the most popular RSM design. It has three parts:

1. FACTORIAL POINTS (2^k):
   Corners of the design space
   Used to estimate linear effects and interactions

2. AXIAL (STAR) POINTS (2k):
   Points along each axis at distance α from center
   Used to estimate quadratic effects

3. CENTER POINTS (n₀):
   Replicates at the center
   Used to estimate pure error and lack of fit

EXAMPLE: 2-FACTOR CCD

  Factorial: (±1, ±1) → 4 points
  Axial: (±α, 0), (0, ±α) → 4 points
  Center: (0, 0) → 3-5 points

  Total: 11-13 runs for 2 factors

CHOOSING ALPHA (α):

  α = 1: Face-centered (CCD-F)
    - All points on cube faces
    - Only 3 levels needed

  α = 2^(k/4): Rotatable
    - Uniform prediction variance
    - Requires 5 levels
"""
            }
        ]
    },

    7: {
        "title": "Box-Behnken Design",
        "level": "Graduate",
        "lessons": [
            {
                "title": "Box-Behnken Structure",
                "content": """
BOX-BEHNKEN DESIGN

An alternative to CCD with some advantages:

STRUCTURE:
- Points at midpoints of edges of the cube
- Center points included
- NO corner (extreme) points

3-FACTOR BOX-BEHNKEN:
  12 edge midpoints + 3 center points = 15 runs

  Compare to 3-factor CCD:
  8 factorial + 6 axial + 3 center = 17 runs

ADVANTAGES:
1. Fewer runs than CCD (for 3+ factors)
2. All factors never at extreme levels simultaneously
3. Avoids extreme conditions that might be impractical

DISADVANTAGES:
1. Cannot estimate some interaction terms as precisely
2. No information from corner regions
3. Design is not rotatable

WHEN TO USE:
- When extreme corners are impractical or dangerous
- When you need to minimize runs
- For spherical design regions
"""
            }
        ]
    },

    8: {
        "title": "Model Validation",
        "level": "Graduate",
        "lessons": [
            {
                "title": "Evaluating Model Fit",
                "content": """
HOW GOOD IS YOUR MODEL?

R-SQUARED (R²):
  Proportion of variance explained by the model
  R² = 1 - (SS_residual / SS_total)

  Interpretation:
  - R² = 0.95 means 95% of variation explained
  - Higher is better, but beware of overfitting

ADJUSTED R-SQUARED:
  Penalizes for adding unnecessary terms
  Use this to compare models with different numbers of terms
  If Adj R² << R², you may have too many terms

RMSE (Root Mean Square Error):
  Average prediction error in response units
  Lower is better
  Compare to the range of your response

LACK OF FIT TEST:
  Compares model error to pure error
  If p < 0.05: Model may be inadequate
  Need replicates (center points) for this test

RESIDUAL ANALYSIS:
  Check residuals for:
  - Random scatter (good)
  - Patterns (suggests missing terms)
  - Outliers (investigate those runs)
"""
            }
        ]
    },

    9: {
        "title": "Optimization",
        "level": "Graduate",
        "lessons": [
            {
                "title": "Single Response Optimization",
                "content": """
FINDING THE OPTIMUM

Once your model is validated, find optimal conditions:

GRAPHICAL METHOD:
  1. Generate contour plot
  2. Find the center of the smallest contour
  3. Read off factor values

NUMERICAL METHOD:
  1. Take derivative of model = 0
  2. Solve for factor values
  3. Check if it's max, min, or saddle

CONSTRAINTS:
  Often you have practical constraints:
  - Temperature must be ≤ 50°C (safety)
  - Time must be ≤ 60 min (cost)
  - pH between 4 and 8 (stability)

  Constrained optimization finds the best within limits

CONFIRMATION:
  ALWAYS run confirmation experiments at the predicted optimum!
  - Run 3-5 replicates
  - Calculate mean and 95% CI
  - Check if prediction falls within CI
"""
            },
            {
                "title": "Multiple Response Optimization",
                "content": """
MULTIPLE RESPONSES: DESIRABILITY FUNCTION

Often you have multiple responses to optimize:
  - Maximize yield
  - Minimize impurities
  - Target a specific particle size

DESIRABILITY APPROACH:

1. Define goals for each response:
   - Maximize: d = (y - L)/(U - L)
   - Minimize: d = (U - y)/(U - L)
   - Target: d = 1 at target, decreases away

2. Scale each to desirability (0 to 1):
   d = 0: Unacceptable
   d = 1: Ideal

3. Combine into overall desirability:
   D = (d₁ × d₂ × ... × dₖ)^(1/k)

   Geometric mean ensures ALL responses must be acceptable

4. Find factor settings that maximize D

EXAMPLE:
  Goal 1: Maximize dissolution (want > 80%)
  Goal 2: Minimize particle size (want < 200 nm)

  Find conditions where both are satisfied!
"""
            }
        ]
    },

    10: {
        "title": "Case Studies & QbD",
        "level": "Graduate",
        "lessons": [
            {
                "title": "Quality by Design in Pharmaceuticals",
                "content": """
QUALITY BY DESIGN (QbD)

QbD is a systematic approach to pharmaceutical development
that uses DOE extensively.

KEY QbD CONCEPTS:

1. QUALITY TARGET PRODUCT PROFILE (QTPP):
   Define what the product should achieve

2. CRITICAL QUALITY ATTRIBUTES (CQAs):
   Properties that must be controlled
   Example: Dissolution rate, content uniformity

3. CRITICAL PROCESS PARAMETERS (CPPs):
   Process variables affecting CQAs
   Example: Mixing time, granulation temperature

4. DESIGN SPACE:
   Region where process changes don't affect quality
   Established through DOE studies

   "Operating within the design space is not considered
   a change" - ICH Q8

DOE IN QbD:
1. Screen factors to identify CPPs (Fractional factorial)
2. Optimize to find design space (RSM)
3. Validate with confirmation runs
4. Document in regulatory submission
"""
            },
            {
                "title": "Complete Workflow Example",
                "content": """
CASE STUDY: TABLET FORMULATION

OBJECTIVE: Optimize immediate-release tablet formulation

STEP 1: DEFINE FACTORS AND RESPONSE
  Factors:
  - Binder concentration (2-5%)
  - Compression force (5-15 kN)
  - Disintegrant level (2-8%)

  Responses:
  - Dissolution at 30 min (target: >80%)
  - Hardness (target: 4-8 kN)

STEP 2: CHOOSE DESIGN
  Box-Behnken design
  15 runs + 3 center points = 18 total

STEP 3: EXECUTE EXPERIMENTS
  - Randomize run order
  - Maintain controlled conditions
  - Record all responses

STEP 4: ANALYZE DATA
  - Fit quadratic models
  - Check R² and residuals
  - Identify significant terms

STEP 5: OPTIMIZE
  - Use desirability for multiple responses
  - Apply practical constraints
  - Find optimal region

STEP 6: VALIDATE
  - Run confirmation batches
  - Verify predictions
  - Document design space

TRY IT: Use all tabs to work through this complete example!
"""
            }
        ]
    }
}


def get_module_titles():
    """Get list of module titles for dropdown."""
    return [f"Module {num}: {data['title']}" for num, data in sorted(MODULES.items())]


def get_module_content(module_num):
    """Get content for a specific module."""
    return MODULES.get(module_num, {})
