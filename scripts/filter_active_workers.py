"""
Filter ATUS dataset to include only active workers (work_hours > 0).
Follows proper data pipeline practices:
- Read from data/cleaned/
- Do not modify existing files
- Save new outputs to data/cleaned/
"""

import pandas as pd
import os

# Step 1: Load the cleaned dataset
print("Step 1: Loading cleaned dataset...")
cleaned_file_path = "data/cleaned/atus_sleep_work.csv"
cleaned_file_path = os.path.abspath(cleaned_file_path)

df = pd.read_csv(cleaned_file_path)
print(f"✓ Loaded {df.shape[0]:,} rows × {df.shape[1]} columns")

# Store original statistics for comparison
original_mean_sleep = df['sleep_hours'].mean()
original_std_sleep = df['sleep_hours'].std()
original_mean_work = df['work_hours'].mean()
original_std_work = df['work_hours'].std()

# Step 2: Filter dataset to include only rows where work_hours > 0
print("\nStep 2: Filtering for active workers (work_hours > 0)...")
filtered_df = df[df['work_hours'] > 0].copy()
print(f"✓ Filtered to {filtered_df.shape[0]:,} rows (removed {df.shape[0] - filtered_df.shape[0]:,} rows)")

# Step 3: Calculate statistics for filtered dataset
print("\nStep 3: Calculating statistics for filtered dataset...")
filtered_mean_sleep = filtered_df['sleep_hours'].mean()
filtered_std_sleep = filtered_df['sleep_hours'].std()
filtered_mean_work = filtered_df['work_hours'].mean()
filtered_std_work = filtered_df['work_hours'].std()

# Step 4: Save filtered dataset
print("\nStep 4: Saving filtered dataset...")
output_file = os.path.join(os.path.dirname(cleaned_file_path), "atus_sleep_work_active.csv")
filtered_df.to_csv(output_file, index=False)
print(f"✓ Saved to: {output_file}")

# Step 5: Display results
print("\n" + "="*60)
print("FILTERED DATASET SUMMARY")
print("="*60)
print(f"\nNumber of people in filtered dataset: {filtered_df.shape[0]:,}")
print(f"Percentage of total: {(filtered_df.shape[0] / df.shape[0] * 100):.1f}%")

print("\n" + "="*60)
print("STATISTICS COMPARISON")
print("="*60)

print("\nSleep Hours:")
print(f"  Original:  Mean = {original_mean_sleep:.2f}h, Std = {original_std_sleep:.2f}h")
print(f"  Filtered:  Mean = {filtered_mean_sleep:.2f}h, Std = {filtered_std_sleep:.2f}h")
print(f"  Change:    {filtered_mean_sleep - original_mean_sleep:+.2f}h")

print("\nWork Hours:")
print(f"  Original:  Mean = {original_mean_work:.2f}h, Std = {original_std_work:.2f}h")
print(f"  Filtered:  Mean = {filtered_mean_work:.2f}h, Std = {filtered_std_work:.2f}h")
print(f"  Change:    {filtered_mean_work - original_mean_work:+.2f}h")

# Step 6: Explain how filtering changed the results
print("\n" + "="*60)
print("EXPLANATION OF FILTERING IMPACT")
print("="*60)
print("""
Filtering for active workers (work_hours > 0) changed the results:

1. Work Hours:
   - The mean work hours increased from {:.2f}h to {:.2f}h
   - This is expected because we removed all zero-work entries
   - The filtered dataset now only includes people who actually worked

2. Sleep Hours:
   - The mean sleep hours changed from {:.2f}h to {:.2f}h ({:+.2f}h)
   - This suggests that people who work sleep {:.2f} hours {} on average
   - The change may reflect differences in sleep patterns between workers and non-workers

3. Sample Size:
   - Reduced from {:,} to {:,} people ({:.1f}% of original)
   - This represents the subset of the population that engaged in work activities
""".format(
    original_mean_work, filtered_mean_work,
    original_mean_sleep, filtered_mean_sleep, filtered_mean_sleep - original_mean_sleep,
    abs(filtered_mean_sleep - original_mean_sleep),
    "more" if filtered_mean_sleep > original_mean_sleep else "less",
    df.shape[0], filtered_df.shape[0], (filtered_df.shape[0] / df.shape[0] * 100)
))

print("\n" + "="*60)
print("FILE SAVE CONFIRMATION")
print("="*60)
if os.path.exists(output_file):
    file_size = os.path.getsize(output_file) / 1024  # KB
    print(f"✓ File saved successfully")
    print(f"  Path: {output_file}")
    print(f"  Size: {file_size:.2f} KB")
else:
    print("✗ File save failed - file not found")
