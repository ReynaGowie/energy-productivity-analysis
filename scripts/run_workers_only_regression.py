"""
Run weighted regression analysis on workers only and compare to full sample.

This script:
1. Loads and prepares the ATUS dataset
2. Filters to workers only (work_hours > 0)
3. Runs weighted least squares regression with robust standard errors
4. Compares work_hours coefficient to original model
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from pathlib import Path


def load_and_prepare_data():
    """
    Load cleaned dataset and prepare for regression.
    """
    print("=" * 60)
    print("STEP 1: PREPARE DATA")
    print("=" * 60)
    
    # Load cleaned data
    cleaned_path = Path("data/cleaned/atus_prepared.csv")
    print(f"Loading from: {cleaned_path}")
    
    df = pd.read_csv(cleaned_path)
    print(f"Initial dataset shape: {df.shape}")
    
    # Keep only rows with valid key variables
    initial_rows = len(df)
    df = df.dropna(subset=['sleep_hours', 'work_hours', 'TUFNWGTP'])
    
    # Filter out invalid weights (must be positive)
    df = df[df['TUFNWGTP'] > 0]
    
    # Also ensure regression variables are valid
    regression_vars = ['sleep_hours', 'work_hours', 'commute_hours', 'TEAGE', 
                       'TESEX', 'TELFS', 'TRDPFTPT', 'TRCHILDNUM', 'is_weekend', 'TUYEAR']
    df = df.dropna(subset=regression_vars)
    
    dropped_rows = initial_rows - len(df)
    
    print(f"Dropped {dropped_rows} rows with missing or invalid values")
    print(f"Dataset shape after cleaning: {df.shape}")
    
    # Filter to workers only
    initial_workers = len(df)
    df = df[df['work_hours'] > 0].copy()
    non_workers_dropped = initial_workers - len(df)
    
    print(f"Filtered to workers only (work_hours > 0)")
    print(f"Dropped {non_workers_dropped} non-workers")
    print(f"Final dataset shape: {df.shape}")
    
    # Create age_squared
    df['age_squared'] = df['TEAGE'] ** 2
    print("Created age_squared = TEAGE^2")
    
    return df


def run_weighted_regression(df):
    """
    Run weighted least squares regression with robust standard errors.
    """
    print("\n" + "=" * 60)
    print("STEP 2: RUN WEIGHTED REGRESSION (WORKERS ONLY)")
    print("=" * 60)
    
    # Define regression formula
    formula = (
        'sleep_hours ~ work_hours + commute_hours + TEAGE + age_squared + '
        'TESEX + TELFS + TRDPFTPT + TRCHILDNUM + is_weekend + TUYEAR'
    )
    
    print("Model specification:")
    print(formula)
    print("\nUsing Weighted Least Squares (WLS)")
    print("Weights: TUFNWGTP")
    print("Standard errors: Robust (HC3)")
    
    # Fit weighted regression with robust standard errors
    model = smf.wls(
        formula,
        data=df,
        weights=df['TUFNWGTP']
    ).fit(cov_type='HC3')
    
    return model


def compare_coefficients(model, original_coef=-0.1769):
    """
    Compare work_hours coefficient to original model.
    """
    print("\n" + "=" * 60)
    print("STEP 3: COMPARISON TO ORIGINAL MODEL")
    print("=" * 60)
    
    # Extract work_hours coefficient
    new_coef = model.params['work_hours']
    new_se = model.bse['work_hours']
    new_p = model.pvalues['work_hours']
    
    difference = new_coef - original_coef
    
    print("\n" + "-" * 60)
    print("WORK HOURS COEFFICIENT COMPARISON")
    print("-" * 60)
    print(f"Original model (full sample): {original_coef:.4f}")
    print(f"Workers only model:          {new_coef:.4f}")
    print(f"Difference:                  {difference:.4f}")
    print(f"Percent change:              {(difference / abs(original_coef)) * 100:.2f}%")
    
    print("\n" + "-" * 60)
    print("WORKERS ONLY MODEL DETAILS")
    print("-" * 60)
    print(f"Coefficient: {new_coef:.4f}")
    print(f"Standard Error: {new_se:.4f}")
    print(f"p-value: {new_p:.4e}")
    
    print("\n" + "-" * 60)
    print("INTERPRETATION")
    print("-" * 60)
    
    # Assess whether the relationship changes meaningfully
    if abs(difference) < 0.02:
        print("The coefficient changed very little (< 0.02).")
        print("This suggests the relationship between work hours and sleep")
        print("is similar for workers and the full sample.")
    elif abs(difference) < 0.05:
        print("The coefficient changed moderately (< 0.05).")
        print("This suggests a small but potentially meaningful difference")
        print("in the relationship when restricting to workers only.")
    else:
        print("The coefficient changed substantially (>= 0.05).")
        print("This suggests the relationship between work hours and sleep")
        print("differs meaningfully when restricting to workers only.")
    
    # Direction of change
    if difference > 0:
        print(f"\nThe coefficient is {difference:.4f} larger (less negative) for workers only.")
        print("This means the negative effect of work on sleep is slightly weaker")
        print("when we exclude non-workers from the sample.")
    else:
        print(f"\nThe coefficient is {abs(difference):.4f} smaller (more negative) for workers only.")
        print("This means the negative effect of work on sleep is slightly stronger")
        print("when we restrict to workers only.")
    
    # Practical significance
    print("\n" + "-" * 60)
    print("PRACTICAL SIGNIFICANCE")
    print("-" * 60)
    print(f"Original model: Each additional work hour → {abs(original_coef):.4f} hours less sleep")
    print(f"Workers only:   Each additional work hour → {abs(new_coef):.4f} hours less sleep")
    
    print(f"\nFor an 8-hour work day:")
    print(f"  - Original model: {abs(original_coef * 8):.2f} hours less sleep")
    print(f"  - Workers only:   {abs(new_coef * 8):.2f} hours less sleep")
    print(f"  - Difference:      {abs(difference * 8):.2f} hours")
    
    # Conclusion
    print("\n" + "-" * 60)
    print("CONCLUSION")
    print("-" * 60)
    
    if abs(difference) < 0.02:
        print("The relationship does NOT change meaningfully.")
        print("The effect of work hours on sleep is robust across samples.")
    elif abs(difference) < 0.05:
        print("The relationship changes SLIGHTLY.")
        print("There is a small but notable difference when restricting to workers.")
    else:
        print("The relationship changes MEANINGFULLY.")
        print("The effect of work hours on sleep differs substantially for workers.")
    
    print("\n" + "=" * 60)


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("WEIGHTED REGRESSION ANALYSIS - WORKERS ONLY")
    print("Sleep Hours as a Function of Work Hours and Controls")
    print("=" * 60)
    
    # Step 1: Prepare data
    df = load_and_prepare_data()
    
    # Step 2: Run regression
    model = run_weighted_regression(df)
    
    # Step 3: Display results
    print("\n" + "=" * 60)
    print("REGRESSION SUMMARY (WORKERS ONLY)")
    print("=" * 60)
    print(model.summary())
    
    # Step 4: Compare coefficients
    compare_coefficients(model, original_coef=-0.1769)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
