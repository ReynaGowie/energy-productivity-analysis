"""
Run weighted regression analysis of sleep hours on work hours and controls.

This script:
1. Loads and prepares the ATUS dataset
2. Runs weighted least squares regression with robust standard errors
3. Saves and interprets results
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
    
    # Create age_squared
    df['age_squared'] = df['TEAGE'] ** 2
    print("Created age_squared = TEAGE^2")
    
    # Ensure categorical variables are properly encoded
    # TESEX: 1 = Male, 2 = Female (keep as numeric)
    # TELFS: 1 = Employed, 2-3 = Unemployed, 4 = Not in labor force
    # TRDPFTPT: 1 = Full-time, 2 = Part-time
    # is_weekend: 0 = Weekday, 1 = Weekend
    
    print("Categorical encodings:")
    print("  - TESEX (1=Male, 2=Female)")
    print("  - TELFS (1=Employed, 2-3=Unemployed, 4=Not in labor force)")
    print("  - TRDPFTPT (1=Full-time, 2=Part-time)")
    print("  - is_weekend (0=Weekday, 1=Weekend)")
    
    return df


def run_weighted_regression(df):
    """
    Run weighted least squares regression with robust standard errors.
    
    Model:
    sleep_hours = β0 + β1*work_hours + β2*commute_hours + β3*TEAGE + 
                  β4*age_squared + β5*TESEX + β6*TELFS + β7*TRDPFTPT + 
                  β8*TRCHILDNUM + β9*is_weekend + β10*TUYEAR
    """
    print("\n" + "=" * 60)
    print("STEP 2: RUN WEIGHTED REGRESSION")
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


def display_results(model):
    """
    Display regression results.
    """
    print("\n" + "=" * 60)
    print("STEP 3: OUTPUT RESULTS")
    print("=" * 60)
    
    # Print full summary
    print("\nRegression Summary:")
    print("-" * 60)
    print(model.summary())
    
    # Extract key statistics
    print("\n" + "=" * 60)
    print("KEY STATISTICS")
    print("=" * 60)
    print(f"R-squared: {model.rsquared:.4f}")
    print(f"Adjusted R-squared: {model.rsquared_adj:.4f}")
    print(f"F-statistic: {model.fvalue:.4f}")
    print(f"Prob (F-statistic): {model.f_pvalue:.4e}")
    print(f"Number of observations: {int(model.nobs)}")
    
    return model


def save_results(model):
    """
    Save regression results to CSV.
    """
    print("\n" + "=" * 60)
    print("SAVING RESULTS")
    print("=" * 60)
    
    # Create results dataframe
    results_df = pd.DataFrame({
        'variable': model.params.index,
        'coefficient': model.params.values,
        'std_error': model.bse.values,
        't_statistic': model.tvalues.values,
        'p_value': model.pvalues.values,
        'ci_lower': model.conf_int()[0].values,
        'ci_upper': model.conf_int()[1].values
    })
    
    # Add model statistics at the end
    model_stats = pd.DataFrame({
        'variable': ['R-squared', 'Adjusted R-squared', 'F-statistic', 'F_pvalue', 'n_obs'],
        'coefficient': [model.rsquared, model.rsquared_adj, model.fvalue, model.f_pvalue, model.nobs],
        'std_error': [np.nan, np.nan, np.nan, np.nan, np.nan],
        't_statistic': [np.nan, np.nan, np.nan, np.nan, np.nan],
        'p_value': [np.nan, np.nan, np.nan, np.nan, np.nan],
        'ci_lower': [np.nan, np.nan, np.nan, np.nan, np.nan],
        'ci_upper': [np.nan, np.nan, np.nan, np.nan, np.nan]
    })
    
    results_df = pd.concat([results_df, model_stats], ignore_index=True)
    
    # Save to file
    output_path = Path("outputs/tables/regression_results.csv")
    results_df.to_csv(output_path, index=False)
    print(f"Saved to: {output_path}")
    
    return results_df


def interpret_results(model):
    """
    Print interpretation of regression results.
    """
    print("\n" + "=" * 60)
    print("STEP 4: INTERPRETATION")
    print("=" * 60)
    
    # Extract work_hours coefficient
    work_coef = model.params['work_hours']
    work_se = model.bse['work_hours']
    work_p = model.pvalues['work_hours']
    
    print("\n" + "-" * 60)
    print("EFFECT OF WORK HOURS ON SLEEP HOURS")
    print("-" * 60)
    print(f"Coefficient: {work_coef:.4f}")
    print(f"Standard Error: {work_se:.4f}")
    print(f"p-value: {work_p:.4e}")
    
    # Interpret magnitude
    print("\n" + "-" * 60)
    print("MAGNITUDE OF RELATIONSHIP")
    print("-" * 60)
    
    if abs(work_coef) < 0.1:
        strength = "very weak"
    elif abs(work_coef) < 0.3:
        strength = "weak"
    elif abs(work_coef) < 0.5:
        strength = "moderate"
    else:
        strength = "strong"
    
    print(f"The relationship is {strength}.")
    print(f"\nEach additional hour of work is associated with ")
    print(f"{abs(work_coef):.4f} {'fewer' if work_coef < 0 else 'more'} hours of sleep, ")
    print(f"holding all other factors constant.")
    
    # Statistical significance
    print("\n" + "-" * 60)
    print("STATISTICAL SIGNIFICANCE")
    print("-" * 60)
    
    if work_p < 0.001:
        sig = "highly statistically significant"
    elif work_p < 0.01:
        sig = "statistically significant at the 1% level"
    elif work_p < 0.05:
        sig = "statistically significant at the 5% level"
    elif work_p < 0.10:
        sig = "marginally statistically significant"
    else:
        sig = "not statistically significant"
    
    print(f"The effect is {sig} (p = {work_p:.4e}).")
    
    # Practical significance
    print("\n" + "-" * 60)
    print("PRACTICAL SIGNIFICANCE")
    print("-" * 60)
    
    print(f"For example:")
    print(f"  - A person who works 8 hours vs 0 hours is expected to sleep ")
    print(f"    {abs(work_coef * 8):.2f} hours {'less' if work_coef < 0 else 'more'}.")
    print(f"  - A person who works 4 hours vs 8 hours is expected to sleep ")
    print(f"    {abs(work_coef * 4):.2f} hours {'more' if work_coef < 0 else 'less'}.")
    
    # Role of controls
    print("\n" + "-" * 60)
    print("ROLE OF CONTROL VARIABLES")
    print("-" * 60)
    
    print("The model controls for:")
    print("  - Commute hours")
    print("  - Age (linear and squared)")
    print("  - Sex")
    print("  - Employment status")
    print("  - Full-time/part-time status")
    print("  - Number of children")
    print("  - Weekend vs weekday")
    print("  - Year")
    
    print("\nThese controls help isolate the specific effect of work hours")
    print("on sleep hours, accounting for confounding factors.")
    
    # Model fit
    print("\n" + "-" * 60)
    print("MODEL FIT")
    print("-" * 60)
    
    print(f"R-squared: {model.rsquared:.4f}")
    print(f"The model explains {model.rsquared * 100:.1f}% of the variation in sleep hours.")
    
    if model.rsquared < 0.2:
        print("This suggests that other unobserved factors also influence sleep patterns.")
    elif model.rsquared < 0.4:
        print("This is a moderate amount of explained variation.")
    else:
        print("This is a substantial amount of explained variation.")
    
    print("\n" + "=" * 60)


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("WEIGHTED REGRESSION ANALYSIS")
    print("Sleep Hours as a Function of Work Hours and Controls")
    print("=" * 60)
    
    # Step 1: Prepare data
    df = load_and_prepare_data()
    
    # Step 2: Run regression
    model = run_weighted_regression(df)
    
    # Step 3: Display results
    model = display_results(model)
    
    # Step 3: Save results
    results_df = save_results(model)
    
    # Step 4: Interpret results
    interpret_results(model)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print("\nRegression results saved to outputs/tables/regression_results.csv")


if __name__ == "__main__":
    main()
