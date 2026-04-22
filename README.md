# Energy vs Time: Modeling Sleep and Work Behavior

> A data-driven analysis of why time is a poor proxy for human capacity.

## Overview
Productivity systems assume consistent schedules and linear time-capacity relationships. This project tests those assumptions using 240,000+ observations from the American Time Use Survey (ATUS), examining whether human sleep and work patterns align with productivity system models. The analysis is fully reproducible and supported by a complete code pipeline (see How to Reproduce below).

## Key Insight
Human behavior is not only variable but nonlinear. The impact of work on sleep accelerates at higher levels of work, indicating that time cannot be treated as a linear proxy for capacity.

## Why This Matters
Most productivity systems, AI scheduling tools, and time management frameworks treat time as a fixed, linear resource. This analysis shows that real human behavior violates those assumptions at scale. For AI systems that model or optimize human schedules, accounting for nonlinear constraints and biological variability is not optional—it's foundational to accuracy and effectiveness.

## Data
- Source: American Time Use Survey (ATUS)
- Sample size: 244,000+ observations
- Nationally representative (survey weights applied)

## Methods
- Data cleaning and feature engineering
- Weighted descriptive statistics
- Subgroup analysis (employment, age, sex)
- Weighted least squares regression (WLS)
- Nonlinear modeling (quadratic term)
- Marginal effects analysis

## Key Findings

### 1. Extreme Variability
- 57% of observations include zero work hours
- Sleep and work patterns vary widely across individuals
- No single "typical" schedule exists in the data

### 2. Limited Explanatory Power
- Linear model: +1 hour of work → ~0.18 fewer hours of sleep
- R² ≈ 0.15 means the linear model explains only 15% of variation
- Most sleep variation is driven by factors not captured by work hours alone

### 3. Core Finding: Nonlinear Effects
- Marginal sleep cost increases with work hours
- Thresholds:
  - ~6.86 hours → moderate effect begins
  - ~9.80 hours → strong effect begins
- The relationship is nonlinear and concave downward: each additional work hour costs more sleep at higher total work levels

### 4. Structural Differences
- Weekend sleep increases by ~0.9 hours
- Temporal structure significantly affects sleep patterns independent of work hours

> Overall: Human behavior is structured but not standardized, and constrained in nonlinear ways.

## Visualizations

![Work Distribution](outputs/figures/work_distribution.png)
*Distribution of work hours across the full sample*

![Sleep Distribution (Workers)](outputs/figures/sleep_distribution_workers.png)
*Sleep hours distribution for workers only*

![Sleep vs Work Scatter](outputs/figures/sleep_vs_work_scatter.png)
*Scatter plot showing the relationship between sleep and work hours*

![Nonlinear Sleep-Work Curve](outputs/figures/nonlinear_sleep_work_curve.png)
*Nonlinear relationship with marginal effects showing accelerating sleep costs at higher work levels*

## Explore the Analysis
This notebook provides a simplified, visual walkthrough of the analysis for easier exploration. See [notebooks/exploration_summary.ipynb](notebooks/exploration_summary.ipynb).

## Project Structure
```
energy-productivity-analysis/
├── data/
│   ├── raw/
│   │   └── atussum-0324/
│   │       └── atussum_0324.dat
│   └── cleaned/
│       ├── atus_prepared.csv
│       ├── atus_sleep_work.csv
│       └── atus_sleep_work_active.csv
├── docs/
├── notebooks/
├── outputs/
│   ├── figures/
│   │   ├── sleep_distribution_workers.png
│   │   ├── sleep_vs_work_scatter.png
│   │   ├── work_distribution.png
│   │   └── nonlinear_sleep_work_curve.png
│   └── tables/
│       ├── weighted_full_sample_stats.csv
│       ├── weighted_worker_stats.csv
│       ├── weekday_weekend_weighted.csv
│       ├── subgroup_employment.csv
│       ├── subgroup_fulltime_parttime.csv
│       ├── subgroup_age.csv
│       ├── subgroup_sex.csv
│       ├── active_workers_descriptive_stats.csv
│       ├── full_sample_descriptive_stats.csv
│       ├── project_specific_metrics.csv
│       └── regression_results.csv
├── scripts/
│   ├── calculate_descriptive_stats.py
│   ├── calculate_marginal_thresholds.py
│   ├── create_visualizations.py
│   ├── filter_active_workers.py
│   ├── identify_variables.py
│   ├── load_dat_file.py
│   ├── prepare_weighted_stats.py
│   ├── process_atus_sleep_work.py
│   ├── run_regression_with_squared_term.py
│   ├── run_weighted_regression.py
│   ├── run_workers_only_regression.py
│   ├── subgroup_weighted_stats.py
│   ├── visualize_nonlinear_relationship.py
│   └── visualize_sleep_work.py
├── .venv/
└── requirements.txt
```

## Outputs
- Weighted statistics tables
- Subgroup analysis tables
- Regression results
- Visualizations (distributions + nonlinear curve)

## How to Reproduce

```bash
# Install dependencies
pip install -r requirements.txt

# Run analysis in order
python scripts/process_atus_sleep_work.py
python scripts/prepare_weighted_stats.py
python scripts/subgroup_weighted_stats.py
python scripts/run_weighted_regression.py
python scripts/run_regression_with_squared_term.py
python scripts/visualize_nonlinear_relationship.py
```

## Implications
Time is not capacity. Productivity systems that treat hours as a linear proxy for output or energy fundamentally fail because:

- **Time ≠ capacity**: The relationship between work hours and sleep is weak (R² ≈ 0.15) and highly variable
- **Nonlinear constraints**: The cost of additional work accelerates at higher levels—each extra hour costs more when you're already working long hours
- **Limits of fixed systems**: Linear optimization models cannot capture accelerating costs or biological variability

Any system that models or optimizes human time must incorporate nonlinear constraints and biological reality. Fixed schedules and linear proxies are insufficient.

## Data Access
Raw ATUS data is not included in this repository due to file size. Download the data from the official [ATUS download page](https://www.bls.gov/tus/datafiles_0323.htm) and place the file in `data/raw/atussum-0324/` before running the analysis scripts.

## Future Work
- Extend findings to simulation modeling
- Integrate biological and behavioral cycles into scheduling algorithms
- Apply insights to adaptive scheduling systems that respond to nonlinear constraints
