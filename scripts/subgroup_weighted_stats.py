"""
Compute weighted descriptive statistics by subgroups.

This script:
1. Loads the prepared ATUS dataset
2. Computes weighted statistics by employment status, full-time/part-time, age groups, and sex
3. Saves outputs following proper data pipeline practices
"""

import pandas as pd
import numpy as np
from pathlib import Path


def weighted_mean(values, weights):
    """Calculate weighted mean."""
    return np.average(values, weights=weights)


def weighted_std(values, weights):
    """Calculate weighted standard deviation."""
    weighted_avg = np.average(values, weights=weights)
    variance = np.average((values - weighted_avg) ** 2, weights=weights)
    return np.sqrt(variance)


def weighted_percent(condition, weights):
    """Calculate weighted percentage where condition is True."""
    return np.average(condition.astype(int), weights=weights) * 100


def load_data():
    """Load cleaned ATUS dataset."""
    print("=" * 60)
    print("LOADING CLEANED DATASET")
    print("=" * 60)
    
    cleaned_path = Path("data/cleaned/atus_prepared.csv")
    print(f"Loading from: {cleaned_path}")
    
    df = pd.read_csv(cleaned_path)
    print(f"Dataset shape: {df.shape}")
    
    return df


def employment_status_stats(df):
    """
    Compute weighted statistics by employment status (TELFS).
    
    TELFS codes:
    1 = Employed
    2 = Unemployed (on layoff)
    3 = Unemployed (looking)
    4 = Not in labor force
    """
    print("\n" + "=" * 60)
    print("1. EMPLOYMENT STATUS (TELFS)")
    print("=" * 60)
    
    # Map TELFS to categories
    def map_employment(telfs):
        if telfs == 1:
            return 'Employed'
        elif telfs in [2, 3]:
            return 'Unemployed'
        elif telfs == 4:
            return 'Not in labor force'
        else:
            return 'Other'
    
    df['employment_category'] = df['TELFS'].apply(map_employment)
    
    results = []
    for category in ['Employed', 'Unemployed', 'Not in labor force']:
        subset = df[df['employment_category'] == category]
        weights = subset['TUFNWGTP']
        
        if len(subset) == 0:
            continue
        
        results.append({
            'employment_status': category,
            'weighted_mean_sleep_hours': weighted_mean(subset['sleep_hours'], weights),
            'weighted_mean_work_hours': weighted_mean(subset['work_hours'], weights),
            'weighted_percent_sleep_less_than_7': weighted_percent(subset['sleep_hours'] < 7, weights)
        })
    
    stats_df = pd.DataFrame(results)
    
    print("\nWeighted Statistics by Employment Status:")
    print("-" * 60)
    print(stats_df.to_string(index=False))
    
    # Save to file
    output_path = Path("outputs/tables/subgroup_employment.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def fulltime_parttime_stats(df):
    """
    Compute weighted statistics by full-time vs part-time (workers only).
    
    TRDPFTPT codes:
    1 = Full-time
    2 = Part-time
    """
    print("\n" + "=" * 60)
    print("2. FULL-TIME vs PART-TIME (WORKERS ONLY)")
    print("=" * 60)
    
    # Filter to workers only
    workers_df = df[df['is_worker'] == 1].copy()
    print(f"Number of workers: {len(workers_df)}")
    
    # Map TRDPFTPT to categories
    def map_ft_pt(trdpftpt):
        if trdpftpt == 1:
            return 'Full-time'
        elif trdpftpt == 2:
            return 'Part-time'
        else:
            return 'Other'
    
    workers_df['ft_pt_category'] = workers_df['TRDPFTPT'].apply(map_ft_pt)
    
    results = []
    for category in ['Full-time', 'Part-time']:
        subset = workers_df[workers_df['ft_pt_category'] == category]
        weights = subset['TUFNWGTP']
        
        if len(subset) == 0:
            continue
        
        results.append({
            'employment_type': category,
            'weighted_mean_sleep_hours': weighted_mean(subset['sleep_hours'], weights),
            'weighted_mean_work_hours': weighted_mean(subset['work_hours'], weights),
            'weighted_std_sleep_hours': weighted_std(subset['sleep_hours'], weights),
            'weighted_std_work_hours': weighted_std(subset['work_hours'], weights)
        })
    
    stats_df = pd.DataFrame(results)
    
    print("\nWeighted Statistics by Full-Time vs Part-Time:")
    print("-" * 60)
    print(stats_df.to_string(index=False))
    
    # Save to file
    output_path = Path("outputs/tables/subgroup_fulltime_parttime.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def age_group_stats(df):
    """
    Compute weighted statistics by age groups.
    """
    print("\n" + "=" * 60)
    print("3. AGE GROUPS")
    print("=" * 60)
    
    results = []
    for age_group in ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']:
        subset = df[df['age_group'] == age_group]
        weights = subset['TUFNWGTP']
        
        if len(subset) == 0:
            continue
        
        results.append({
            'age_group': age_group,
            'weighted_mean_sleep_hours': weighted_mean(subset['sleep_hours'], weights),
            'weighted_mean_work_hours': weighted_mean(subset['work_hours'], weights)
        })
    
    stats_df = pd.DataFrame(results)
    
    print("\nWeighted Statistics by Age Group:")
    print("-" * 60)
    print(stats_df.to_string(index=False))
    
    # Save to file
    output_path = Path("outputs/tables/subgroup_age.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def compute_sex_stats(df):
    """
    Compute weighted statistics by sex (TESEX).
    
    TESEX codes:
    1 = Male
    2 = Female
    """
    print("\n" + "=" * 60)
    print("4. SEX (TESEX)")
    print("=" * 60)
    
    # Map TESEX to categories
    def map_sex(tesex):
        if tesex == 1:
            return 'Male'
        elif tesex == 2:
            return 'Female'
        else:
            return 'Other'
    
    df['sex_category'] = df['TESEX'].apply(map_sex)
    
    results = []
    for category in ['Male', 'Female']:
        subset = df[df['sex_category'] == category]
        weights = subset['TUFNWGTP']
        
        if len(subset) == 0:
            continue
        
        results.append({
            'sex': category,
            'weighted_mean_sleep_hours': weighted_mean(subset['sleep_hours'], weights),
            'weighted_mean_work_hours': weighted_mean(subset['work_hours'], weights)
        })
    
    stats_df = pd.DataFrame(results)
    
    print("\nWeighted Statistics by Sex:")
    print("-" * 60)
    print(stats_df.to_string(index=False))
    
    # Save to file
    output_path = Path("outputs/tables/subgroup_sex.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def print_key_insights(employment_stats, ft_pt_stats, age_stats, sex_stats):
    """
    Print 5-7 key differences across groups in plain English.
    """
    print("\n" + "=" * 60)
    print("6. KEY INSIGHTS ACROSS SUBGROUPS")
    print("=" * 60)
    
    insights = []
    
    # Employment status insights
    employed_sleep = employment_stats.loc[employment_stats['employment_status'] == 'Employed', 'weighted_mean_sleep_hours'].values[0]
    not_in_lf_sleep = employment_stats.loc[employment_stats['employment_status'] == 'Not in labor force', 'weighted_mean_sleep_hours'].values[0]
    sleep_diff_emp = not_in_lf_sleep - employed_sleep
    
    insights.append(
        f"Employed individuals sleep {sleep_diff_emp:.2f} hours less per day "
        f"than those not in the labor force ({employed_sleep:.2f}h vs {not_in_lf_sleep:.2f}h)."
    )
    
    unemployed_sleep_pct = employment_stats.loc[employment_stats['employment_status'] == 'Unemployed', 'weighted_percent_sleep_less_than_7'].values[0]
    employed_sleep_pct = employment_stats.loc[employment_stats['employment_status'] == 'Employed', 'weighted_percent_sleep_less_than_7'].values[0]
    
    if unemployed_sleep_pct > employed_sleep_pct:
        insights.append(
            f"Unemployed individuals are more likely to sleep less than 7 hours "
            f"({unemployed_sleep_pct:.1f}% vs {employed_sleep_pct:.1f}% for employed)."
        )
    
    # Full-time vs part-time insights
    ft_sleep = ft_pt_stats.loc[ft_pt_stats['employment_type'] == 'Full-time', 'weighted_mean_sleep_hours'].values[0]
    pt_sleep = ft_pt_stats.loc[ft_pt_stats['employment_type'] == 'Part-time', 'weighted_mean_sleep_hours'].values[0]
    
    if ft_sleep < pt_sleep:
        insights.append(
            f"Full-time workers sleep {pt_sleep - ft_sleep:.2f} hours less than part-time workers "
            f"({ft_sleep:.2f}h vs {pt_sleep:.2f}h)."
        )
    
    ft_work = ft_pt_stats.loc[ft_pt_stats['employment_type'] == 'Full-time', 'weighted_mean_work_hours'].values[0]
    pt_work = ft_pt_stats.loc[ft_pt_stats['employment_type'] == 'Part-time', 'weighted_mean_work_hours'].values[0]
    
    insights.append(
        f"Full-time workers average {ft_work:.2f} hours of work per day, "
        f"compared to {pt_work:.2f} hours for part-time workers."
    )
    
    # Age group insights
    youngest_sleep = age_stats.loc[age_stats['age_group'] == '18-24', 'weighted_mean_sleep_hours'].values[0]
    oldest_sleep = age_stats.loc[age_stats['age_group'] == '65+', 'weighted_mean_sleep_hours'].values[0]
    
    if youngest_sleep > oldest_sleep:
        insights.append(
            f"Younger adults (18-24) sleep {youngest_sleep - oldest_sleep:.2f} hours more than "
            f"older adults (65+) ({youngest_sleep:.2f}h vs {oldest_sleep:.2f}h)."
        )
    
    # Sex insights
    male_sleep = sex_stats.loc[sex_stats['sex'] == 'Male', 'weighted_mean_sleep_hours'].values[0]
    female_sleep = sex_stats.loc[sex_stats['sex'] == 'Female', 'weighted_mean_sleep_hours'].values[0]
    
    if abs(male_sleep - female_sleep) > 0.1:
        if male_sleep > female_sleep:
            insights.append(
                f"Men sleep {male_sleep - female_sleep:.2f} hours more than women "
                f"({male_sleep:.2f}h vs {female_sleep:.2f}h)."
            )
        else:
            insights.append(
                f"Women sleep {female_sleep - male_sleep:.2f} hours more than men "
                f"({female_sleep:.2f}h vs {male_sleep:.2f}h)."
            )
    
    # Print insights
    print("\n" + "-" * 60)
    for i, insight in enumerate(insights[:7], 1):
        print(f"{i}. {insight}")
    print("-" * 60)
    
    return insights


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("SUBGROUP WEIGHTED DESCRIPTIVE STATISTICS")
    print("=" * 60)
    
    # Load data
    df = load_data()
    
    # Compute subgroup statistics
    employment_stats = employment_status_stats(df)
    ft_pt_stats = fulltime_parttime_stats(df)
    age_stats = age_group_stats(df)
    sex_stats = compute_sex_stats(df)
    
    # Print key insights
    print_key_insights(employment_stats, ft_pt_stats, age_stats, sex_stats)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print("\nAll subgroup outputs saved to outputs/tables/")


if __name__ == "__main__":
    main()
