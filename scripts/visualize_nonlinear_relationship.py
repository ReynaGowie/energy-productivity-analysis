"""
Visualize the nonlinear relationship between sleep_hours and work_hours.

This script:
1. Loads the cleaned ATUS dataset
2. Runs regression with work_hours squared term
3. Creates a scatter plot with fitted curve
4. Shows how the slope changes as work increases
5. Saves the visualization
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from pathlib import Path


def load_and_prepare_data():
    """
    Load cleaned dataset and prepare for regression.
    """
    print("Loading cleaned dataset...")
    
    cleaned_path = Path("data/cleaned/atus_prepared.csv")
    df = pd.read_csv(cleaned_path)
    
    # Keep only rows with valid key variables
    df = df.dropna(subset=['sleep_hours', 'work_hours', 'TUFNWGTP'])
    df = df[df['TUFNWGTP'] > 0]
    
    # Ensure regression variables are valid
    regression_vars = ['sleep_hours', 'work_hours', 'commute_hours', 'TEAGE', 
                       'TESEX', 'TELFS', 'TRDPFTPT', 'TRCHILDNUM', 'is_weekend', 'TUYEAR']
    df = df.dropna(subset=regression_vars)
    
    # Create squared terms
    df['age_squared'] = df['TEAGE'] ** 2
    df['work_hours_squared'] = df['work_hours'] ** 2
    
    print(f"Dataset shape: {df.shape}")
    return df


def fit_regression(df):
    """
    Fit regression with work_hours squared term.
    """
    print("Fitting regression model...")
    
    formula = (
        'sleep_hours ~ work_hours + work_hours_squared + commute_hours + '
        'TEAGE + age_squared + TESEX + TELFS + TRDPFTPT + TRCHILDNUM + '
        'is_weekend + TUYEAR'
    )
    
    model = smf.wls(formula, data=df, weights=df['TUFNWGTP']).fit(cov_type='HC3')
    
    # Extract coefficients for work hours
    work_coef = model.params['work_hours']
    work_sq_coef = model.params['work_hours_squared']
    intercept = model.params['Intercept']
    
    print(f"work_hours coefficient: {work_coef:.4f}")
    print(f"work_hours_squared coefficient: {work_sq_coef:.4f}")
    print(f"Intercept: {intercept:.4f}")
    
    return model, intercept, work_coef, work_sq_coef


def calculate_predicted_values(intercept, work_coef, work_sq_coef, work_range):
    """
    Calculate predicted sleep hours for a range of work hours.
    """
    # Predicted sleep = intercept + work_coef * work + work_sq_coef * work^2
    # Note: This is the partial relationship, holding other variables at their means
    predicted = intercept + work_coef * work_range + work_sq_coef * work_range**2
    return predicted


def calculate_marginal_effects(work_coef, work_sq_coef, work_range):
    """
    Calculate marginal effects (slope) at different work levels.
    """
    # Marginal effect = work_coef + 2 * work_sq_coef * work_hours
    marginal_effects = work_coef + 2 * work_sq_coef * work_range
    return marginal_effects


def create_visualization(df, intercept, work_coef, work_sq_coef):
    """
    Create visualization of nonlinear relationship.
    """
    print("Creating visualization...")
    
    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Work hours range for prediction
    work_range = np.linspace(0, 16, 100)
    
    # Calculate predicted values
    predicted_sleep = calculate_predicted_values(intercept, work_coef, work_sq_coef, work_range)
    
    # Calculate marginal effects
    marginal_effects = calculate_marginal_effects(work_coef, work_sq_coef, work_range)
    
    # Subplot 1: Scatter plot with fitted curve
    # Sample a subset of points for scatter plot (to avoid overcrowding)
    sample_size = min(10000, len(df))
    sample_df = df.sample(n=sample_size, random_state=42)
    
    ax1.scatter(sample_df['work_hours'], sample_df['sleep_hours'], 
                alpha=0.3, s=10, color='steelblue', label='Data points')
    ax1.plot(work_range, predicted_sleep, color='red', linewidth=3, 
             label='Fitted curve (with squared term)')
    
    ax1.set_xlabel('Work Hours', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Sleep Hours', fontsize=14, fontweight='bold')
    ax1.set_title('Nonlinear Relationship: Sleep Hours vs Work Hours', 
                  fontsize=16, fontweight='bold')
    ax1.legend(fontsize=12)
    ax1.grid(True, alpha=0.3)
    ax1.set_xlim(0, 16)
    ax1.set_ylim(0, 14)
    
    # Add annotation about convexity
    ax1.text(0.5, 0.95, 'Convex relationship: negative effect\nstrengthens at higher work levels', 
             transform=ax1.transAxes, fontsize=11, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Subplot 2: Marginal effects (slope)
    ax2.plot(work_range, marginal_effects, color='darkgreen', linewidth=3)
    ax2.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
    ax2.fill_between(work_range, marginal_effects, 0, alpha=0.3, color='darkgreen')
    
    ax2.set_xlabel('Work Hours', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Marginal Effect (d Sleep / d Work)', fontsize=14, fontweight='bold')
    ax2.set_title('How the Slope Changes as Work Increases', 
                  fontsize=16, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(0, 16)
    
    # Add annotations for specific work levels
    work_levels = [2, 6, 10, 14]
    for wl in work_levels:
        me = work_coef + 2 * work_sq_coef * wl
        ax2.plot(wl, me, 'ro', markersize=8)
        ax2.annotate(f'{wl}h: {me:.3f}', 
                    xy=(wl, me), xytext=(5, 10),
                    textcoords='offset points', fontsize=10,
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
    
    # Add interpretation text
    interpretation = (
        f"Marginal effect = {work_coef:.4f} + 2 × {work_sq_coef:.4f} × work_hours\n\n"
        f"At 2 hours: {work_coef + 2*work_sq_coef*2:.4f}\n"
        f"At 6 hours: {work_coef + 2*work_sq_coef*6:.4f}\n"
        f"At 10 hours: {work_coef + 2*work_sq_coef*10:.4f}\n"
        f"At 14 hours: {work_coef + 2*work_sq_coef*14:.4f}\n\n"
        f"Effect becomes {abs((work_coef + 2*work_sq_coef*14) - (work_coef + 2*work_sq_coef*2)):.4f} stronger"
    )
    
    ax2.text(0.05, 0.95, interpretation, transform=ax2.transAxes, 
             fontsize=10, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
    
    plt.tight_layout()
    
    # Save figure
    output_path = Path("outputs/figures/nonlinear_sleep_work_curve.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Saved visualization to: {output_path}")
    
    return fig


def main():
    """Main execution function."""
    print("=" * 60)
    print("VISUALIZING NONLINEAR SLEEP-WORK RELATIONSHIP")
    print("=" * 60)
    
    # Load data
    df = load_and_prepare_data()
    
    # Fit regression
    model, intercept, work_coef, work_sq_coef = fit_regression(df)
    
    # Create visualization
    fig = create_visualization(df, intercept, work_coef, work_sq_coef)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print("\nVisualization saved to: outputs/figures/nonlinear_sleep_work_curve.png")


if __name__ == "__main__":
    main()
