"""
Calculate work_hours thresholds where marginal effect becomes meaningfully large.

This script:
1. Uses regression coefficients from the nonlinear model
2. Solves for work_hours where marginal effect < -0.20 and < -0.25
3. Prints interpretation in plain English
"""

import numpy as np


def calculate_thresholds(b1, b2):
    """
    Calculate work_hours thresholds where marginal effect reaches specified values.
    
    marginal_effect = b1 + 2 * b2 * work_hours
    
    Solving for work_hours:
    work_hours = (target - b1) / (2 * b2)
    """
    print("=" * 60)
    print("CALCULATING MARGINAL EFFECT THRESHOLDS")
    print("=" * 60)
    
    print(f"\nModel coefficients:")
    print(f"  b1 (work_hours): {b1:.4f}")
    print(f"  b2 (work_hours_squared): {b2:.4f}")
    
    print(f"\nMarginal effect formula:")
    print(f"  marginal_effect = {b1:.4f} + 2 × {b2:.4f} × work_hours")
    print(f"  marginal_effect = {b1:.4f} + {2*b2:.4f} × work_hours")
    
    # Calculate threshold for -0.20
    target_1 = -0.20
    threshold_1 = (target_1 - b1) / (2 * b2)
    
    # Calculate threshold for -0.25
    target_2 = -0.25
    threshold_2 = (target_2 - b1) / (2 * b2)
    
    print("\n" + "=" * 60)
    print("THRESHOLD CALCULATIONS")
    print("=" * 60)
    
    print(f"\nThreshold 1: marginal_effect < -0.20")
    print(f"  Solving: {b1:.4f} + {2*b2:.4f} × work_hours < -0.20")
    print(f"  work_hours > ({target_1:.4f} - {b1:.4f}) / {2*b2:.4f}")
    print(f"  work_hours > {threshold_1:.2f} hours")
    
    print(f"\nThreshold 2: marginal_effect < -0.25")
    print(f"  Solving: {b1:.4f} + {2*b2:.4f} × work_hours < -0.25")
    print(f"  work_hours > ({target_2:.4f} - {b1:.4f}) / {2*b2:.4f}")
    print(f"  work_hours > {threshold_2:.2f} hours")
    
    return threshold_1, threshold_2


def print_interpretation(threshold_1, threshold_2):
    """
    Print interpretation in plain English.
    """
    print("\n" + "=" * 60)
    print("INTERPRETATION")
    print("=" * 60)
    
    print("\n" + "-" * 60)
    print("THRESHOLD 1: MODERATE EFFECT (marginal effect < -0.20)")
    print("-" * 60)
    print(f"At approximately {threshold_1:.2f} hours of work, the marginal effect")
    print(f"on sleep becomes moderately negative (< -0.20 hours per work hour).")
    print(f"\nThis means:")
    print(f"  - Below {threshold_1:.2f} hours: Each additional work hour has a")
    print(f"    relatively small impact on sleep (less than 0.20 hours lost)")
    print(f"  - Above {threshold_1:.2f} hours: Each additional work hour has a")
    print(f"    moderate impact on sleep (more than 0.20 hours lost)")
    
    print("\n" + "-" * 60)
    print("THRESHOLD 2: STRONG EFFECT (marginal effect < -0.25)")
    print("-" * 60)
    print(f"At approximately {threshold_2:.2f} hours of work, the marginal effect")
    print(f"on sleep becomes strongly negative (< -0.25 hours per work hour).")
    print(f"\nThis means:")
    print(f"  - Below {threshold_2:.2f} hours: Each additional work hour has a")
    print(f"    moderate impact on sleep (less than 0.25 hours lost)")
    print(f"  - Above {threshold_2:.2f} hours: Each additional work hour has a")
    print(f"    strong impact on sleep (more than 0.25 hours lost)")
    
    print("\n" + "-" * 60)
    print("PRACTICAL IMPLICATIONS")
    print("-" * 60)
    
    print(f"\n1. The {threshold_1:.2f}-hour threshold:")
    print(f"   - Working 7 hours vs 8 hours: The 8th hour costs ~0.20 hours of sleep")
    print(f"   - This is a moderate but meaningful sleep cost")
    
    print(f"\n2. The {threshold_2:.2f}-hour threshold:")
    print(f"   - Working 10 hours vs 11 hours: The 11th hour costs ~0.25 hours of sleep")
    print(f"   - This is a substantial sleep cost (15 minutes per additional hour)")
    
    print(f"\n3. Accelerating costs:")
    print(f"   - The sleep cost per additional work hour increases as total work hours rise")
    print(f"   - Moving from 6 to 7 hours costs less sleep than 10 to 11 hours")
    print(f"   - Long work days have disproportionately large sleep costs")
    
    print("\n" + "-" * 60)
    print("POLICY RECOMMENDATIONS")
    print("-" * 60)
    
    print(f"\nBased on these thresholds:")
    print(f"  - Standard work days (8 hours) are at the moderate-effect threshold")
    print(f"  - Long work days (10+ hours) exceed the strong-effect threshold")
    print(f"  - Interventions should prioritize reducing work hours above {threshold_1:.2f} hours")
    print(f"  - Part-time work (below {threshold_1:.2f} hours) has minimal sleep costs")
    
    print("\n" + "=" * 60)


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("MARGINAL EFFECT THRESHOLD ANALYSIS")
    print("=" * 60)
    
    # Coefficients from the nonlinear regression
    b1 = -0.0834  # work_hours coefficient
    b2 = -0.0085  # work_hours_squared coefficient
    
    # Calculate thresholds
    threshold_1, threshold_2 = calculate_thresholds(b1, b2)
    
    # Print interpretation
    print_interpretation(threshold_1, threshold_2)
    
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
