# Research-Grade Analysis Plan: Sleep-Work Relationship in ATUS Data

## Overview
This plan outlines the next steps for upgrading the sleep-work analysis to research-grade standards using the American Time Use Survey (ATUS) 2003-2024 data.

## Variable Identification Summary

### ✅ Available Variables Confirmed

**Survey Weights:**
- `TUFNWGTP`: ATUS final weight (primary weight for population estimates)
- `TU20FWGT`: ATUS final weight with 2020 pandemic methodology

**Day of Week / Temporal:**
- `TUDIARYDAY`: Day of week (1=Sunday, 2=Monday, ..., 7=Saturday)
- `TRHOLIDAY`: Holiday flag for diary day
- `TUYEAR`: Year of diary day

**Demographics:**
- `TEAGE`: Age (can categorize into groups)
- `TESEX`: Sex (1=Male, 2=Female)
- `PEEDUCA`: Education level
- `PTDTRACE`: Race (topcoded)
- `PEHSPNON`: Hispanic origin

**Employment Status:**
- `TELFS`: Labor force status (1=Employed, 2=Unemployed, 3=Not in labor force)
- `TRDPFTPT`: Full-time/part-time status (1=Full-time, 2=Part-time, -1=N/A)
- `TEMJOT`: Multiple job holder (1=Yes, 2=No)
- `TEHRUSLT`: Total hours usually worked per week

**Sleep Timing (minutes):**
- `t010101`: Sleeping (primary variable)
- `t010102`: Sleeplessness (quality indicator)
- `t010199`: Other sleep-related activities

**Work Timing (minutes):**
- `t050101`: Work, main job
- `t050102`: Work, other job(s)
- `t180501`: Travel related to working (commute)
- `t180502`: Travel related to work-related activities

**Household Composition:**
- `TRCHILDNUM`: Number of household children under 18
- `TRYHHCHILD`: Age of youngest household child under 18

---

## Proposed Analysis Tables

### 1. Weighted Descriptive Statistics

**Purpose:** Provide nationally representative estimates of sleep and work patterns.

**Variables to include:**
- Sleep hours (t010101 / 60)
- Work hours (t050101 + t050102) / 60
- Commute hours (t180501 / 60)
- Age groups (18-24, 25-34, 35-44, 45-54, 55-64, 65+)
- Sex
- Employment status (employed, unemployed, not in labor force)
- Full-time vs part-time (for employed)
- Education level
- Year (to show trends)

**Weighting:** Use `TUFNWGTP` for all estimates. Consider `TU20FWGT` for 2020+ sensitivity analysis.

**Output:** `outputs/tables/weighted_descriptive_stats.csv`

**Key statistics to report:**
- Weighted means and standard deviations
- Weighted percentages for categorical variables
- Sample sizes (weighted and unweighted)

---

### 2. Weekday vs Weekend Comparison

**Purpose:** Examine how sleep-work patterns differ between weekdays and weekends.

**Variables:**
- Create `is_weekend` indicator from `TUDIARYDAY` (1=Saturday/Sunday, 0=Monday-Friday)
- Exclude holidays using `TRHOLIDAY` flag
- Sleep hours, work hours, commute hours

**Analysis:**
- Weighted t-tests comparing weekday vs weekend
- Weighted mean differences with 95% confidence intervals
- Stratified by employment status (employed only for work hours)

**Output:** `outputs/tables/weekday_weekend_comparison.csv`

**Visualization:** Bar chart showing mean sleep and work hours by weekday/weekend

---

### 3. Subgroup Comparisons

**Purpose:** Examine heterogeneity in sleep-work relationships across demographic and employment groups.

**Subgroups:**
- By employment status: Employed (full-time), Employed (part-time), Unemployed, Not in labor force
- By age group: 18-24, 25-34, 35-44, 45-54, 55-64, 65+
- By sex: Male, Female
- By education: Less than high school, High school, Some college, Bachelor's+, Graduate degree
- By presence of children: No children, Children under 18

**Analysis:**
- Weighted means of sleep and work hours by subgroup
- Weighted ANOVA tests for differences
- Interaction effects (e.g., age × employment status)

**Output:** `outputs/tables/subgroup_comparisons.csv`

**Visualization:** Multi-panel figures showing sleep/work hours across subgroups

---

### 4. Regression Model: Predicting Sleep Hours

**Purpose:** Quantify the relationship between work hours and sleep hours while controlling for confounders.

**Model specification:**
```
sleep_hours = β0 + β1*work_hours + β2*commute_hours + β3*age + β4*age² + β5*sex + 
              β6*education + β7*employment_status + β8*full_time + β9*children + 
              β10*is_weekend + β11*year + ε
```

**Variables:**
- Dependent: Sleep hours (t010101 / 60)
- Key independent: Work hours (t050101 + t050102) / 60
- Controls: Commute hours, age (linear + quadratic), sex, education, employment status, full-time indicator, children indicator, weekend indicator, year fixed effects

**Estimation:**
- Weighted least squares using `TUFNWGTP`
- Robust standard errors
- Consider quantile regression for distributional effects

**Output:** `outputs/tables/regression_results.csv`

**Additional models to consider:**
- Separate models for employed vs unemployed
- Interaction model: work_hours × employment_status
- Quantile regression at 25th, 50th, 75th percentiles

---

## Recommended Analysis Order

### Priority 1: Weighted Descriptive Statistics (Do First)
**Rationale:**
- Establishes baseline understanding of the data
- Required for all subsequent weighted analyses
- Helps identify data quality issues
- Provides context for interpretation

**Prerequisites:**
- Load raw ATUS data with all key variables
- Create derived variables (sleep_hours, work_hours, age_groups, etc.)
- Apply survey weights correctly

---

### Priority 2: Weekday vs Weekend Comparison
**Rationale:**
- Simple, clear hypothesis with strong theoretical foundation
- Builds on descriptive statistics
- Low complexity, high interpretability
- Can identify interesting patterns for deeper investigation

**Prerequisites:**
- Complete Priority 1
- Create weekend indicator variable
- Exclude holidays appropriately

---

### Priority 3: Subgroup Comparisons
**Rationale:**
- Reveals heterogeneity in the relationship
- Important for policy relevance
- Identifies vulnerable or interesting subpopulations
- Builds foundation for regression model specification

**Prerequisites:**
- Complete Priority 1
- Create all subgroup indicators
- Ensure sufficient sample sizes in each subgroup

---

### Priority 4: Regression Model (Do Last)
**Rationale:**
- Most complex analysis
- Requires clean, well-understood data
- Benefits from insights gained in earlier analyses
- Needs careful specification informed by descriptive results

**Prerequisites:**
- Complete all prior analyses
- Finalize variable transformations
- Determine appropriate control variables
- Check for multicollinearity

---

## Data Preparation Requirements

### Script 1: Load and Prepare Data
**Location:** `scripts/load_and_prepare_data.py`

**Tasks:**
- Load raw ATUS data file
- Select key variables identified in variable identification
- Create derived variables:
  - `sleep_hours = t010101 / 60`
  - `work_hours = (t050101 + t050102) / 60`
  - `commute_hours = t180501 / 60`
  - `total_work_related_hours = (t050101 + t050102 + t180501) / 60`
  - `is_weekend = (TUDIARYDAY in [6, 7])`
  - `age_groups = categorize(TEAGE)`
  - `education_groups = categorize(PEEDUCA)`
- Handle missing values
- Apply data quality filters
- Save prepared data to `data/cleaned/atus_prepared.csv`

### Script 2: Weighted Descriptive Statistics
**Location:** `scripts/weighted_descriptive_stats.py`

**Tasks:**
- Calculate weighted means, standard deviations
- Calculate weighted proportions
- Generate table with confidence intervals
- Save to `outputs/tables/weighted_descriptive_stats.csv`

### Script 3: Weekday/Weekend Comparison
**Location:** `scripts/weekday_weekend_comparison.py`

**Tasks:**
- Filter to non-holiday days
- Calculate weighted means by weekday/weekend
- Perform weighted t-tests
- Generate comparison table
- Create visualization
- Save to `outputs/tables/weekday_weekend_comparison.csv`

### Script 4: Subgroup Comparisons
**Location:** `scripts/subgroup_comparisons.py`

**Tasks:**
- Calculate weighted statistics by subgroups
- Perform weighted ANOVA tests
- Generate multi-subgroup comparison table
- Create visualizations
- Save to `outputs/tables/subgroup_comparisons.csv`

### Script 5: Regression Analysis
**Location:** `scripts/regression_analysis.py`

**Tasks:**
- Specify regression model
- Estimate using weighted least squares
- Calculate robust standard errors
- Generate regression table with coefficients, SE, t-stats, p-values
- Perform model diagnostics
- Save to `outputs/tables/regression_results.csv`

---

## Quality Assurance Checklist

- [ ] Verify survey weight application matches BLS guidelines
- [ ] Check for reasonable distributions of all variables
- [ ] Validate sleep and work hour ranges (0-24 hours)
- [ ] Ensure sufficient sample sizes for all subgroup analyses
- [ ] Test for multicollinearity in regression model
- [ ] Verify weekend/holiday coding is correct
- [ ] Check for missing data patterns
- [ ] Validate that weighted totals match known population totals (if available)

---

## Notes on ATUS Data Structure

- The ATUS is a diary-based survey where respondents report all activities for a 24-hour period
- Each respondent is assigned one diary day (not necessarily representative of their typical day)
- Weights account for day-of-week sampling, nonresponse, and demographic calibration
- The data spans 2003-2024, allowing for trend analysis
- Sample size: ~252,808 respondents over the full period
- Activity codes (t010101, t050101, etc.) represent minutes spent in each activity
