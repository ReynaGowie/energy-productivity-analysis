"""
Run weighted regression with work_hours squared term to test for non-linearity.

This script:
1. Loads and prepares the ATUS dataset
2. Adds work_hours^2 term to the model
3. Runs weighted least squares regression with robust standard errors
4. Tests if the squared term is significant
5. Interprets whether the relationship changes at higher work levels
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
    
    # Create squared terms
    df['age_squared'] = df['TEAGE'] ** 2
    df['work_hours_squared'] = df['work_hours'] ** 2
    print("Created age_squared = TEAGE^2")
    print("Created work_hours_squared = work_hours^2")
    
    return df


def run_weighted_regression(df):
    """
    Run weighted least squares regression with work_hours squared term.
    """
    print("\n" + "=" * 60)
    print("STEP 2: RUN WEIGHTED REGRESSION WITH SQUARED TERM")
    print("=" * 60)
    
    # Define regression formula with work_hours^2
    formula = (
        'sleep_hours ~ work_hours + work_hours_squared + commute_hours + '
        'TEAGE + age_squared + TESEX + TELFS + TRDPFTPT + TRCHILDNUM + '
        'is_weekend + TUYEAR'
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


def analyze_squared_term(model):
    """
    Analyze the work_hours squared term.
    """
    print("\n" + "=" * 60)
    print("STEP 3: ANALYZE SQUARED TERM")
    print("=" * 60)
    
    # Extract coefficients for work_hours and work_hours^2
    work_coef = model.params['work_hours']
    work_sq_coef = model.params['work_hours_squared']
    work_se = model.bse['work_hours']
    work_sq_se = model.bse['work_hours_squared']
    work_p = model.pvalues['work_hours']
    work_sq_p = model.pvalues['work_hours_squared']
    
    print("\n" + "-" * 60)
    print("COEFFICIENTS FOR WORK HOURS")
    print("-" * 60)
    print(f"work_hours:           {work_coef:.4f} (SE: {work_se:.4f}, p: {work_p:.4e})")
    print(f"work_hours_squared:    {work_sq_coef:.4f} (SE: {work_sq_se:.4f}, p: {work_sq_p:.4e})")
    
    print("\n" + "-" * 60)
    print("IS THE SQUARED TERM SIGNIFICANT?")
    print("-" * 60)
    
    if work_sq_p < 0.001:
        print(f"The squared term is HIGHLY SIGNIFICANT (p = {work_sq_p:.4e}).")
        print("This indicates a non-linear relationship between work hours and sleep.")
    elif work_sq_p < 0.01:
        print(f"The squared term is SIGNIFICANT at the 1% level (p = {work_sq_p:.4e}).")
        print("This suggests a non-linear relationship between work hours and sleep.")
    elif work_sq_p < 0.05:
        print(f"The squared term is SIGNIFICANT at the 5% level (p = {work_sq_p:.4e}).")
        print("This provides evidence of a non-linear relationship.")
    elif work_sq_p < 0.10:
        print(f"The squared term is MARGINALLY SIGNIFICANT (p = {work_sq_p:.4e}).")
        print("There is weak evidence of non-linearity.")
    else:
        print(f"The squared term is NOT SIGNIFICANT (p = {work_sq_p:.4e}).")
        print("The relationship appears to be linear.")
    
    return work_coef, work_sq_coef, work_sq_p


def calculate_marginal_effects(work_coef, work_sq_coef):
    """
    Calculate marginal effects at different work hour levels.
    """
    print("\n" + "=" * 60)
    print("STEP 4: MARGINAL EFFECTS AT DIFFERENT WORK LEVELS")
    print("=" * 60)
    
    print("\n" + "-" * 60)
    print("MARGINAL EFFECT OF WORK ON SLEEP")
    print("-" * 60)
    print("The marginal effect is: d(sleep)/d(work) = β1 + 2*β2*work_hours")
    print(f"Where β1 = {work_coef:.4f} and β2 = {work_sq_coef:.4f}")
    
    work_levels = [0, 2, 4, 6, 8, 10, 12]
    
    print("\nWork Hours | Marginal Effect | Interpretation")
    print("-" * 60)
    
    for wh in work_levels:
        marginal_effect = work_coef + 2 * work_sq_coef * wh
        print(f"{wh:10d} | {marginal_effect:14.4f} | ", end="")
        
        if marginal_effect < -0.3:
            print("Strong negative effect")
        elif marginal_effect < -0.2:
            print("Moderate negative effect")
        elif marginal_effect < -0.1:
            print("Weak negative effect")
        elif marginal_effect < 0:
            print("Very weak negative effect")
        elif marginal_effect < 0.1:
            print("Very weak positive effect")
        elif marginal_effect < 0.2:
            print("Weak positive effect")
        else:
            print("Moderate/strong positive effect")
    
    return work_levels


def interpret_nonlinearity(work_coef, work_sq_coef, work_sq_p):
    """
    Interpret whether the relationship changes at higher work levels.
    """
    print("\n" + "=" * 60)
    print("STEP 5: INTERPRETATION")
    print("=" * 60)
    
    print("\n" + "-" * 60)
    print("DIRECTION OF NON-LINEARITY")
    print("-" * 60)
    
    if work_sq_coef > 0:
        print("The squared term is POSITIVE.")
        print("This means the relationship is CONCAVE (U-shaped).")
        print("\nAs work hours increase, the negative effect on sleep weakens.")
        print("At very high work hours, the effect might even become positive.")
        print("(Though this may not be realistic - likely extrapolation beyond data.)")
    else:
        print("The squared term is NEGATIVE.")
        print("This means the relationship is CONVEX (inverted U-shaped).")
        print("\nAs work hours increase, the negative effect on sleep STRENGTHENS.")
        print("Each additional hour of work has a larger negative impact at higher levels.")
    
    print("\n" + "-" * 60)
    print("DOES THE RELATIONSHIP CHANGE AT HIGHER WORK LEVELS?")
    print("-" * 60)
    
    if work_sq_p < 0.05:
        print("YES, the relationship changes significantly at higher work levels.")
        
        # Calculate effect at low vs high work hours
        low_work = 2
        high_work = 10
        
        low_effect = work_coef + 2 * work_sq_coef * low_work
        high_effect = work_coef + 2 * work_sq_coef * high_work
        
        print(f"\nAt {low_work} hours of work: marginal effect = {low_effect:.4f}")
        print(f"At {high_work} hours of work: marginal effect = {high_effect:.4f}")
        
        if work_sq_coef < 0:
            print(f"\nThe negative effect is {abs(high_effect - low_effect):.4f} stronger at high work levels.")
            print("This suggests diminishing returns or accelerating costs of long work hours.")
        else:
            print(f"\nThe negative effect is {abs(high_effect - low_effect):.4f} weaker at high work levels.")
            print("This might indicate adaptation or other compensatory behaviors.")
    else:
        print("NO, the relationship does NOT change significantly at higher work levels.")
        print("The linear model adequately captures the relationship.")
        print("The effect of work hours on sleep is constant across work levels.")
    
    print("\n" + "-" * 60)
    print("PRACTICAL IMPLICATIONS")
    print("-" * 60)
    
    if work_sq_p < 0.05:
        if work_sq_coef < 0:
            print("The convex relationship suggests that:")
            print("  - Moving from 4 to 8 hours has a larger sleep cost than 0 to 4 hours")
            print("  - Long work hours (10+) may have disproportionately large negative effects")
            print("  - Policy interventions should focus on reducing extreme work hours")
        else:
            print("The concave relationship suggests that:")
            print("  - The sleep cost of additional work hours diminishes at high levels")
            print("  - This might reflect biological limits or compensatory mechanisms")
            print("  - However, this may be extrapolation beyond the observed data range")
    else:
        print("The linear relationship suggests that:")
        print("  - Each additional hour of work has the same effect on sleep")
        print("  - The sleep cost is constant regardless of total work hours")
        print("  - Simple linear policies are appropriate")
    
    print("\n" + "=" * 60)


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("WEIGHTED REGRESSION WITH WORK_HOURS SQUARED TERM")
    print("Testing for Non-Linearity in Work-Sleep Relationship")
    print("=" * 60)
    
    # Step 1: Prepare data
    df = load_and_prepare_data()
    
    # Step 2: Run regression
    model = run_weighted_regression(df)
    
    # Step 3: Display results
    print("\n" + "=" * 60)
    print("REGRESSION SUMMARY")
    print("=" * 60)
    print(model.summary())
    
    # Step 4: Analyze squared term
    work_coef, work_sq_coef, work_sq_p = analyze_squared_term(model)
    
    # Step 5: Calculate marginal effects
    work_levels = calculate_marginal_effects(work_coef, work_sq_coef)
    
    # Step 6: Interpret nonlinearity
    interpret_nonlinearity(work_coef, work_sq_coef, work_sq_p)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
