"""
Calculate comprehensive descriptive statistics for ATUS sleep and work data.
Follows proper data pipeline practices:
- Read from data/cleaned/
- Save outputs to outputs/tables/
- Print results to terminal and save to files
"""

import pandas as pd
import numpy as np
import os

# Step 1: Load both datasets
print("Step 1: Loading datasets...")
full_sample_path = "data/cleaned/atus_sleep_work.csv"
active_workers_path = "data/cleaned/atus_sleep_work_active.csv"

full_sample = pd.read_csv(full_sample_path)
active_workers = pd.read_csv(active_workers_path)

print(f"✓ Full sample: {full_sample.shape[0]:,} rows")
print(f"✓ Active workers: {active_workers.shape[0]:,} rows")

# Step 2: Function to calculate descriptive statistics
def calculate_descriptive_stats(df, dataset_name):
    """Calculate comprehensive descriptive statistics for a dataset."""
    print(f"\nCalculating statistics for {dataset_name}...")
    
    stats_dict = {}
    
    for col in ['sleep_hours', 'work_hours']:
        data = df[col]
        
        # Basic statistics
        col_stats = {
            'count': data.count(),
            'mean': data.mean(),
            'median': data.median(),
            'std': data.std(),
            'min': data.min(),
            'q25': data.quantile(0.25),
            'q75': data.quantile(0.75),
            'max': data.max(),
            'range': data.max() - data.min(),
            'iqr': data.quantile(0.75) - data.quantile(0.25),
            'cv': data.std() / data.mean() if data.mean() != 0 else np.nan,
            'skewness': data.skew(),
            'kurtosis': data.kurtosis()
        }
        
        # Calculate outliers using IQR rule (1.5 * IQR)
        q1 = data.quantile(0.25)
        q3 = data.quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outliers = data[(data < lower_bound) | (data > upper_bound)]
        col_stats['outlier_count'] = len(outliers)
        col_stats['outlier_percent'] = (len(outliers) / len(data)) * 100
        
        stats_dict[col] = col_stats
    
    # Convert to DataFrame
    stats_df = pd.DataFrame(stats_dict).T
    return stats_df

# Calculate statistics for both datasets
full_sample_stats = calculate_descriptive_stats(full_sample, "Full Sample")
active_workers_stats = calculate_descriptive_stats(active_workers, "Active Workers")

print("✓ Descriptive statistics calculated")

# Step 3: Calculate project-specific metrics
print("\nStep 3: Calculating project-specific metrics...")

project_metrics = {
    'metric': [],
    'value': [],
    'description': []
}

# Percent of full sample with work_hours == 0
pct_zero_work = (full_sample['work_hours'] == 0).sum() / len(full_sample) * 100
project_metrics['metric'].append('pct_full_sample_zero_work')
project_metrics['value'].append(pct_zero_work)
project_metrics['description'].append('Percent of full sample with work_hours == 0')

# Percent of active workers with work_hours >= 8
pct_work_8plus = (active_workers['work_hours'] >= 8).sum() / len(active_workers) * 100
project_metrics['metric'].append('pct_active_workers_work_8plus')
project_metrics['value'].append(pct_work_8plus)
project_metrics['description'].append('Percent of active workers with work_hours >= 8')

# Percent of full sample with sleep_hours < 7
pct_sleep_lt7 = (full_sample['sleep_hours'] < 7).sum() / len(full_sample) * 100
project_metrics['metric'].append('pct_full_sample_sleep_lt7')
project_metrics['value'].append(pct_sleep_lt7)
project_metrics['description'].append('Percent of full sample with sleep_hours < 7')

# Percent of full sample with sleep_hours > 9
pct_sleep_gt9 = (full_sample['sleep_hours'] > 9).sum() / len(full_sample) * 100
project_metrics['metric'].append('pct_full_sample_sleep_gt9')
project_metrics['value'].append(pct_sleep_gt9)
project_metrics['description'].append('Percent of full sample with sleep_hours > 9')

# Percent of active workers with sleep_hours < 7
pct_active_sleep_lt7 = (active_workers['sleep_hours'] < 7).sum() / len(active_workers) * 100
project_metrics['metric'].append('pct_active_workers_sleep_lt7')
project_metrics['value'].append(pct_active_sleep_lt7)
project_metrics['description'].append('Percent of active workers with sleep_hours < 7')

# Percent of active workers with sleep_hours > 9
pct_active_sleep_gt9 = (active_workers['sleep_hours'] > 9).sum() / len(active_workers) * 100
project_metrics['metric'].append('pct_active_workers_sleep_gt9')
project_metrics['value'].append(pct_active_sleep_gt9)
project_metrics['description'].append('Percent of active workers with sleep_hours > 9')

# Correlation between sleep_hours and work_hours in active-worker dataset
correlation = active_workers['sleep_hours'].corr(active_workers['work_hours'])
project_metrics['metric'].append('correlation_sleep_work_active')
project_metrics['value'].append(correlation)
project_metrics['description'].append('Correlation between sleep_hours and work_hours (active workers)')

project_metrics_df = pd.DataFrame(project_metrics)
print("✓ Project-specific metrics calculated")

# Step 4: Create output directory and save results
print("\nStep 4: Saving results to outputs/tables/...")
output_dir = "outputs/tables"
output_dir = os.path.abspath(output_dir)
os.makedirs(output_dir, exist_ok=True)

# Save descriptive statistics
full_sample_stats_file = os.path.join(output_dir, "full_sample_descriptive_stats.csv")
active_workers_stats_file = os.path.join(output_dir, "active_workers_descriptive_stats.csv")
project_metrics_file = os.path.join(output_dir, "project_specific_metrics.csv")

full_sample_stats.to_csv(full_sample_stats_file)
active_workers_stats.to_csv(active_workers_stats_file)
project_metrics_df.to_csv(project_metrics_file, index=False)

print(f"✓ Saved: {full_sample_stats_file}")
print(f"✓ Saved: {active_workers_stats_file}")
print(f"✓ Saved: {project_metrics_file}")

# Step 5: Print results to terminal
print("\n" + "="*70)
print("DESCRIPTIVE STATISTICS - FULL SAMPLE")
print("="*70)
print(full_sample_stats.round(2))

print("\n" + "="*70)
print("DESCRIPTIVE STATISTICS - ACTIVE WORKERS")
print("="*70)
print(active_workers_stats.round(2))

print("\n" + "="*70)
print("PROJECT-SPECIFIC METRICS")
print("="*70)
print(project_metrics_df.to_string(index=False))

# Step 6: Plain-English interpretation
print("\n" + "="*70)
print("INTERPRETATION OF KEY FINDINGS")
print("="*70)
print(f"""
1. Work Participation:
   - {pct_zero_work:.1f}% of the full sample reported zero work hours
   - This includes retirees, students, unemployed individuals, and others not working
   - Only {(100 - pct_zero_work):.1f}% of the population engaged in work activities

2. Work Hours Among Active Workers:
   - Among those who work, {pct_work_8plus:.1f}% work 8+ hours per day
   - The average active worker works {active_workers_stats.loc['work_hours', 'mean']:.2f} hours/day
   - Work hours show moderate variability (CV = {active_workers_stats.loc['work_hours', 'cv']:.2f})

3. Sleep Patterns - Full Sample:
   - {pct_sleep_lt7:.1f}% sleep less than 7 hours (potentially sleep-deprived)
   - {pct_sleep_gt9:.1f}% sleep more than 9 hours (potentially oversleeping)
   - Average sleep: {full_sample_stats.loc['sleep_hours', 'mean']:.2f} hours/day

4. Sleep Patterns - Active Workers:
   - {pct_active_sleep_lt7:.1f}% of workers sleep less than 7 hours
   - {pct_active_sleep_gt9:.1f}% of workers sleep more than 9 hours
   - Workers sleep {full_sample_stats.loc['sleep_hours', 'mean'] - active_workers_stats.loc['sleep_hours', 'mean']:.2f} hours less on average

5. Sleep-Work Relationship:
   - Correlation: {correlation:.3f} ({'weak negative' if correlation < -0.1 else 'weak positive' if correlation > 0.1 else 'negligible'})
   - This suggests {'people who work tend to sleep slightly less' if correlation < 0 else 'minimal direct relationship'} between work and sleep hours

6. Data Quality:
   - Sleep hours: {full_sample_stats.loc['sleep_hours', 'outlier_percent']:.1f}% outliers in full sample
   - Work hours: {active_workers_stats.loc['work_hours', 'outlier_percent']:.1f}% outliers in active workers
   - Outliers may represent data errors or genuine extreme cases
""")

print("\n" + "="*70)
print("FILES SAVED SUCCESSFULLY")
print("="*70)
print(f"Full sample stats: {full_sample_stats_file}")
print(f"Active workers stats: {active_workers_stats_file}")
print(f"Project metrics: {project_metrics_file}")
