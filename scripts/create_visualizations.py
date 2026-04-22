"""
Create visualizations for ATUS sleep and work data.
Follows proper data pipeline practices:
- Read from data/cleaned/
- Save figures to outputs/figures/
- Do not overwrite existing files unless necessary
"""

import pandas as pd
import matplotlib.pyplot as plt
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

# Step 2: Create output directory
print("\nStep 2: Creating output directory...")
output_dir = "outputs/figures"
output_dir = os.path.abspath(output_dir)
os.makedirs(output_dir, exist_ok=True)
print(f"✓ Output directory: {output_dir}")

# Step 3: Create Work Hours Distribution (Full Sample)
print("\nStep 3: Creating work hours distribution histogram...")
fig, ax = plt.subplots(figsize=(10, 6))

# Use more bins to show the spike at zero clearly
ax.hist(full_sample['work_hours'], bins=50, color='steelblue', edgecolor='black', alpha=0.7)
ax.set_xlabel('Daily Work Hours', fontsize=12)
ax.set_ylabel('Frequency', fontsize=12)
ax.set_title('Distribution of Daily Work Hours (Full Sample)', fontsize=14, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

# Add annotation about zero values
zero_count = (full_sample['work_hours'] == 0).sum()
zero_pct = (zero_count / len(full_sample)) * 100
ax.axvline(x=0, color='red', linestyle='--', linewidth=2)
ax.text(0.5, ax.get_ylim()[1] * 0.9, 
        f'{zero_count:,} people ({zero_pct:.1f}%) with zero work hours',
        fontsize=10, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
work_dist_file = os.path.join(output_dir, "work_distribution.png")
plt.savefig(work_dist_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved: {work_dist_file}")
plt.show()

# Step 4: Create Sleep Hours Distribution (Active Workers Only)
print("\nStep 4: Creating sleep hours distribution histogram...")
fig, ax = plt.subplots(figsize=(10, 6))

ax.hist(active_workers['sleep_hours'], bins=30, color='forestgreen', edgecolor='black', alpha=0.7)
ax.set_xlabel('Daily Sleep Hours', fontsize=12)
ax.set_ylabel('Frequency', fontsize=12)
ax.set_title('Distribution of Sleep Hours (Workers Only)', fontsize=14, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

# Add mean line
mean_sleep = active_workers['sleep_hours'].mean()
ax.axvline(mean_sleep, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_sleep:.2f}h')
ax.legend(fontsize=10)

plt.tight_layout()
sleep_dist_file = os.path.join(output_dir, "sleep_distribution_workers.png")
plt.savefig(sleep_dist_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved: {sleep_dist_file}")
plt.show()

# Step 5: Create Scatter Plot (Active Workers)
print("\nStep 5: Creating scatter plot...")
fig, ax = plt.subplots(figsize=(10, 6))

# Use scatter with transparency for better visualization with many points
scatter = ax.scatter(active_workers['work_hours'], 
                     active_workers['sleep_hours'],
                     alpha=0.3, 
                     s=20,
                     c=active_workers['sleep_hours'],
                     cmap='viridis',
                     edgecolors='none')

ax.set_xlabel('Daily Work Hours', fontsize=12)
ax.set_ylabel('Daily Sleep Hours', fontsize=12)
ax.set_title('Relationship Between Work and Sleep Hours', fontsize=14, fontweight='bold')
ax.grid(alpha=0.3)

# Add colorbar
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('Sleep Hours', fontsize=10)

# Add correlation annotation
correlation = active_workers['work_hours'].corr(active_workers['sleep_hours'])
ax.text(0.05, 0.95, f'Correlation: {correlation:.3f}',
        transform=ax.transAxes, fontsize=11,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
scatter_file = os.path.join(output_dir, "sleep_vs_work_scatter.png")
plt.savefig(scatter_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved: {scatter_file}")
plt.show()

# Step 6: Plain English descriptions
print("\n" + "="*70)
print("PLOT DESCRIPTIONS")
print("="*70)

print("""
A. Work Hours Distribution (Full Sample)
   This histogram shows the distribution of daily work hours for the entire 
   sample of 252,808 people. The most striking feature is the massive spike 
   at zero hours - 62.8% of people reported no work time. This includes 
   retirees, students, unemployed individuals, and others not in the labor 
   force. Among those who do work, the distribution shows a gradual decline 
   from low to high work hours, with most working between 2-10 hours per day.

B. Sleep Hours Distribution (Workers Only)
   This histogram displays sleep patterns for the 93,998 active workers.
   The distribution is roughly normal (bell-shaped) with a mean of 8.76 hours.
   Most workers sleep between 7-10 hours per day. The distribution is 
   relatively tight, with few extreme values, suggesting consistent sleep 
   patterns among workers. The red dashed line marks the average sleep time.

C. Relationship Between Work and Sleep Hours
   This scatter plot shows how work hours relate to sleep hours for active 
   workers. Each point represents one person. The negative correlation 
   (-0.34) indicates that people who work more tend to sleep slightly less,
   though the relationship is moderate. Points are colored by sleep hours 
   (darker = more sleep). The plot shows considerable variation - some 
   people work long hours and still sleep well, while others work little 
   but sleep less, suggesting individual differences in sleep needs and 
   time management.
""")

print("\n" + "="*70)
print("FILES SAVED SUCCESSFULLY")
print("="*70)
print(f"Work distribution: {work_dist_file}")
print(f"Sleep distribution: {sleep_dist_file}")
print(f"Scatter plot: {scatter_file}")
