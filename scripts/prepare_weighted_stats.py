"""
Prepare ATUS dataset and compute weighted descriptive statistics.

This script:
1. Loads and cleans the ATUS dataset
2. Creates derived variables and indicators
3. Computes weighted descriptive statistics using survey weights
4. Saves outputs following proper data pipeline practices
"""

import pandas as pd
import numpy as np
from pathlib import Path


def load_and_prepare_data():
    """
    Load ATUS dataset and select relevant columns.
    Create derived variables and indicators.
    """
    print("=" * 60)
    print("STEP 1: LOAD AND PREPARE DATA")
    print("=" * 60)
    
    # Load raw data
    raw_path = Path("data/raw/atussum-0324/atussum_0324.dat")
    print(f"Loading data from: {raw_path}")
    
    df = pd.read_csv(raw_path, delimiter=",")
    print(f"Initial dataset shape: {df.shape}")
    
    # Select relevant columns
    columns = [
        'TUFNWGTP',      # survey weight
        'TUDIARYDAY',    # day of week
        'TRHOLIDAY',     # holiday flag
        'TUYEAR',        # year
        'TEAGE',         # age
        'TESEX',         # sex
        'TELFS',         # labor force status
        'TRDPFTPT',      # full-time/part-time
        'TEHRUSLT',      # usual weekly hours
        'PEEDUCA',       # education
        'TRCHILDNUM',    # number of children
        'TRYHHCHILD',    # youngest child age
        't010101',       # sleep minutes
        't050101',       # main job work
        't050102',       # other job work
        't180501'        # commute
    ]
    
    df = df[columns].copy()
    print(f"Selected {len(columns)} columns")
    
    # Create derived variables (convert minutes to hours)
    df['sleep_hours'] = df['t010101'] / 60
    df['work_hours'] = (df['t050101'] + df['t050102']) / 60
    df['commute_hours'] = df['t180501'] / 60
    df['total_work_related_hours'] = (df['t050101'] + df['t050102'] + df['t180501']) / 60
    
    print("Created derived variables:")
    print("  - sleep_hours")
    print("  - work_hours")
    print("  - commute_hours")
    print("  - total_work_related_hours")
    
    # Create indicators
    df['is_weekend'] = df['TUDIARYDAY'].isin([1, 7]).astype(int)
    df['is_holiday'] = df['TRHOLIDAY']
    df['is_worker'] = (df['work_hours'] > 0).astype(int)
    
    print("Created indicators:")
    print("  - is_weekend (1 if Sunday or Saturday)")
    print("  - is_holiday")
    print("  - is_worker (1 if work_hours > 0)")
    
    # Create age groups
    def get_age_group(age):
        if age < 25:
            return '18-24'
        elif age < 35:
            return '25-34'
        elif age < 45:
            return '35-44'
        elif age < 55:
            return '45-54'
        elif age < 65:
            return '55-64'
        else:
            return '65+'
    
    df['age_group'] = df['TEAGE'].apply(get_age_group)
    print("Created age groups: 18-24, 25-34, 35-44, 45-54, 55-64, 65+")
    
    # Drop rows with missing key variables
    initial_rows = len(df)
    df = df.dropna(subset=['sleep_hours', 'work_hours', 'TUFNWGTP'])
    dropped_rows = initial_rows - len(df)
    
    print(f"Dropped {dropped_rows} rows with missing key variables")
    print(f"Final dataset shape: {df.shape}")
    
    # Save cleaned dataset
    cleaned_path = Path("data/cleaned/atus_prepared.csv")
    df.to_csv(cleaned_path, index=False)
    print(f"Saved cleaned dataset to: {cleaned_path}")
    
    return df


def weighted_mean(values, weights):
    """Calculate weighted mean."""
    return np.average(values, weights=weights)


def weighted_std(values, weights):
    """Calculate weighted standard deviation."""
    weighted_avg = np.average(values, weights=weights)
    variance = np.average((values - weighted_avg) ** 2, weights=weights)
    return np.sqrt(variance)


def weighted_median(values, weights):
    """Calculate weighted median."""
    sorted_indices = np.argsort(values)
    sorted_values = values[sorted_indices]
    sorted_weights = weights[sorted_indices]
    
    cumsum = np.cumsum(sorted_weights)
    total_weight = cumsum[-1]
    half_weight = total_weight / 2
    
    median_idx = np.searchsorted(cumsum, half_weight)
    return sorted_values[median_idx]


def weighted_percent(condition, weights):
    """Calculate weighted percentage where condition is True."""
    return np.average(condition.astype(int), weights=weights) * 100


def compute_full_sample_stats(df):
    """
    Compute weighted descriptive statistics for full sample.
    """
    print("\n" + "=" * 60)
    print("STEP 2: WEIGHTED DESCRIPTIVE STATISTICS - FULL SAMPLE")
    print("=" * 60)
    
    weights = df['TUFNWGTP']
    
    # Calculate weighted statistics
    stats = {
        'metric': [
            'weighted_mean_sleep_hours',
            'weighted_mean_work_hours',
            'weighted_median_sleep_hours',
            'weighted_median_work_hours',
            'weighted_std_sleep_hours',
            'weighted_std_work_hours',
            'weighted_percent_work_hours_zero',
            'weighted_percent_sleep_less_than_7',
            'weighted_percent_sleep_more_than_9'
        ],
        'value': [
            weighted_mean(df['sleep_hours'], weights),
            weighted_mean(df['work_hours'], weights),
            weighted_median(df['sleep_hours'].values, weights.values),
            weighted_median(df['work_hours'].values, weights.values),
            weighted_std(df['sleep_hours'], weights),
            weighted_std(df['work_hours'], weights),
            weighted_percent(df['work_hours'] == 0, weights),
            weighted_percent(df['sleep_hours'] < 7, weights),
            weighted_percent(df['sleep_hours'] > 9, weights)
        ]
    }
    
    stats_df = pd.DataFrame(stats)
    
    # Print results
    print("\nWeighted Statistics - Full Sample:")
    print("-" * 50)
    for _, row in stats_df.iterrows():
        print(f"{row['metric']}: {row['value']:.4f}")
    
    # Save to file
    output_path = Path("outputs/tables/weighted_full_sample_stats.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def compute_worker_stats(df):
    """
    Compute weighted descriptive statistics for workers only.
    """
    print("\n" + "=" * 60)
    print("STEP 2: WEIGHTED DESCRIPTIVE STATISTICS - WORKERS ONLY")
    print("=" * 60)
    
    workers_df = df[df['is_worker'] == 1].copy()
    weights = workers_df['TUFNWGTP']
    
    print(f"Number of workers (weighted): {weights.sum():.0f}")
    print(f"Number of workers (unweighted): {len(workers_df)}")
    
    # Calculate weighted statistics
    stats = {
        'metric': [
            'weighted_mean_sleep_hours',
            'weighted_mean_work_hours',
            'weighted_std_sleep_hours',
            'weighted_std_work_hours',
            'weighted_percent_work_8_plus_hours',
            'weighted_percent_sleep_less_than_7'
        ],
        'value': [
            weighted_mean(workers_df['sleep_hours'], weights),
            weighted_mean(workers_df['work_hours'], weights),
            weighted_std(workers_df['sleep_hours'], weights),
            weighted_std(workers_df['work_hours'], weights),
            weighted_percent(workers_df['work_hours'] >= 8, weights),
            weighted_percent(workers_df['sleep_hours'] < 7, weights)
        ]
    }
    
    stats_df = pd.DataFrame(stats)
    
    # Print results
    print("\nWeighted Statistics - Workers Only:")
    print("-" * 50)
    for _, row in stats_df.iterrows():
        print(f"{row['metric']}: {row['value']:.4f}")
    
    # Save to file
    output_path = Path("outputs/tables/weighted_worker_stats.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def compute_weekday_weekend_stats(df):
    """
    Compute weighted statistics for weekday vs weekend (excluding holidays).
    """
    print("\n" + "=" * 60)
    print("STEP 3: WEEKDAY VS WEEKEND (WEIGHTED)")
    print("=" * 60)
    
    # Exclude holidays
    non_holiday_df = df[df['is_holiday'] == 0].copy()
    print(f"Excluded holidays: {len(df) - len(non_holiday_df)} observations")
    
    weights = non_holiday_df['TUFNWGTP']
    
    # Weekday stats
    weekday_df = non_holiday_df[non_holiday_df['is_weekend'] == 0]
    weekday_weights = weekday_df['TUFNWGTP']
    
    # Weekend stats
    weekend_df = non_holiday_df[non_holiday_df['is_weekend'] == 1]
    weekend_weights = weekend_df['TUFNWGTP']
    
    print(f"Weekday observations (unweighted): {len(weekday_df)}")
    print(f"Weekend observations (unweighted): {len(weekend_df)}")
    
    stats = {
        'period': ['weekday', 'weekday', 'weekend', 'weekend'],
        'metric': ['sleep_hours', 'work_hours', 'sleep_hours', 'work_hours'],
        'weighted_mean': [
            weighted_mean(weekday_df['sleep_hours'], weekday_weights),
            weighted_mean(weekday_df['work_hours'], weekday_weights),
            weighted_mean(weekend_df['sleep_hours'], weekend_weights),
            weighted_mean(weekend_df['work_hours'], weekend_weights)
        ]
    }
    
    stats_df = pd.DataFrame(stats)
    
    # Print results
    print("\nWeighted Statistics - Weekday vs Weekend:")
    print("-" * 50)
    print(stats_df.to_string(index=False))
    
    # Save to file
    output_path = Path("outputs/tables/weekday_weekend_weighted.csv")
    stats_df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    
    return stats_df


def print_interpretation(full_stats, worker_stats, weekday_weekend_stats):
    """
    Print interpretation of results.
    """
    print("\n" + "=" * 60)
    print("STEP 5: INTERPRETATION")
    print("=" * 60)
    
    print("\n" + "-" * 60)
    print("WEIGHTED VS UNWEIGHTED DIFFERENCES")
    print("-" * 60)
    print("Survey weights adjust for the complex sampling design of ATUS.")
    print("Weighted estimates better represent the U.S. population.")
    print("Without weights, certain demographic groups may be over-")
    print("or under-represented in the sample.")
    
    print("\n" + "-" * 60)
    print("VARIABILITY")
    print("-" * 60)
    sleep_std = full_stats.loc[full_stats['metric'] == 'weighted_std_sleep_hours', 'value'].values[0]
    work_std = full_stats.loc[full_stats['metric'] == 'weighted_std_work_hours', 'value'].values[0]
    
    print(f"Sleep hours standard deviation: {sleep_std:.2f} hours")
    print(f"Work hours standard deviation: {work_std:.2f} hours")
    
    if sleep_std > 2:
        print("-> High variability in sleep patterns across the population")
    if work_std > 3:
        print("-> High variability in work hours across the population")
    
    print("\n" + "-" * 60)
    print("WEEKDAY VS WEEKEND DIFFERENCES")
    print("-" * 60)
    
    weekday_sleep = weekday_weekend_stats.loc[
        (weekday_weekend_stats['period'] == 'weekday') & 
        (weekday_weekend_stats['metric'] == 'sleep_hours'), 
        'weighted_mean'
    ].values[0]
    
    weekend_sleep = weekday_weekend_stats.loc[
        (weekday_weekend_stats['period'] == 'weekend') & 
        (weekday_weekend_stats['metric'] == 'sleep_hours'), 
        'weighted_mean'
    ].values[0]
    
    weekday_work = weekday_weekend_stats.loc[
        (weekday_weekend_stats['period'] == 'weekday') & 
        (weekday_weekend_stats['metric'] == 'work_hours'), 
        'weighted_mean'
    ].values[0]
    
    weekend_work = weekday_weekend_stats.loc[
        (weekday_weekend_stats['period'] == 'weekend') & 
        (weekday_weekend_stats['metric'] == 'work_hours'), 
        'weighted_mean'
    ].values[0]
    
    sleep_diff = weekend_sleep - weekday_sleep
    work_diff = weekday_work - weekend_work
    
    print(f"Sleep: {weekday_sleep:.2f}h (weekday) vs {weekend_sleep:.2f}h (weekend)")
    print(f"-> Difference: {sleep_diff:.2f} hours")
    
    print(f"\nWork: {weekday_work:.2f}h (weekday) vs {weekend_work:.2f}h (weekend)")
    print(f"-> Difference: {work_diff:.2f} hours")
    
    if abs(sleep_diff) > 0.5:
        print("-> Substantial weekday/weekend difference in sleep patterns")
    if abs(work_diff) > 1:
        print("-> Large weekday/weekend difference in work hours")
    
    print("\n" + "=" * 60)


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("ATUS DATA PREPARATION AND WEIGHTED STATISTICS")
    print("=" * 60)
    
    # Step 1: Load and prepare data
    df = load_and_prepare_data()
    
    # Step 2: Compute weighted statistics
    full_stats = compute_full_sample_stats(df)
    worker_stats = compute_worker_stats(df)
    
    # Step 3: Compute weekday vs weekend stats
    weekday_weekend_stats = compute_weekday_weekend_stats(df)
    
    # Step 5: Print interpretation
    print_interpretation(full_stats, worker_stats, weekday_weekend_stats)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print("\nAll outputs saved to outputs/tables/")
    print("Cleaned dataset saved to data/cleaned/atus_prepared.csv")


if __name__ == "__main__":
    main()
