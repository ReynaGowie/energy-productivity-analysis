"""
Process ATUS dataset to extract sleep and work hours.
Follows proper data pipeline practices:
- Read from data/raw/
- Do not modify raw data
- Save cleaned data to data/cleaned/
"""

import pandas as pd
import os

# Step 1: Load the ATUS dataset from raw data directory
print("Step 1: Loading ATUS dataset from raw data...")
raw_file_path = "data/raw/atussum-0324/atussum_0324.dat"
raw_file_path = os.path.abspath(raw_file_path)

df = pd.read_csv(raw_file_path, delimiter=",")
print(f"✓ Loaded {df.shape[0]:,} rows × {df.shape[1]} columns")

# Step 2: Identify sleeping columns (t010101) and work columns (t05).
# Note: use t010101 (Sleeping) ONLY, to match the weighted regression pipeline
# (prepare_weighted_stats.py) and the paper's headline 7.91h figure. The broader
# t01 group is all of Personal Care (grooming, health self-care, etc.) and would
# overstate the recovery measure (~8.76h).
print("\nStep 2: Identifying sleep and work activity columns...")
sleep_columns = [col for col in df.columns if col.startswith("t010101")]
t05_columns = [col for col in df.columns if col.startswith("t05")]

print(f"✓ Found {len(sleep_columns)} sleeping column(s) (t010101)")
print(f"✓ Found {len(t05_columns)} t05 columns (work)")

# Step 3: Create total minutes columns
print("\nStep 3: Calculating total minutes for sleep and work...")
df['total_sleep_minutes'] = df[sleep_columns].sum(axis=1)
df['total_work_minutes'] = df[t05_columns].sum(axis=1)
print("✓ Created total_sleep_minutes and total_work_minutes")

# Step 4: Convert minutes to hours
print("\nStep 4: Converting minutes to hours...")
df['sleep_hours'] = df['total_sleep_minutes'] / 60
df['work_hours'] = df['total_work_minutes'] / 60
print("✓ Created sleep_hours and work_hours")

# Step 5: Create cleaned dataset with only sleep_hours and work_hours
print("\nStep 5: Creating cleaned dataset...")
cleaned_df = df[['sleep_hours', 'work_hours']].copy()
print(f"✓ Cleaned dataset shape: {cleaned_df.shape}")

# Step 6: Save cleaned dataset to data/cleaned/
print("\nStep 6: Saving cleaned dataset...")
cleaned_dir = "data/cleaned"
cleaned_dir = os.path.abspath(cleaned_dir)
os.makedirs(cleaned_dir, exist_ok=True)

output_file = os.path.join(cleaned_dir, "atus_sleep_work.csv")
cleaned_df.to_csv(output_file, index=False)
print(f"✓ Saved to: {output_file}")

# Step 7: Display first 5 rows and statistics
print("\n" + "="*60)
print("CLEANED DATASET PREVIEW")
print("="*60)
print("\nFirst 5 rows:")
print(cleaned_df.head())

print("\n" + "="*60)
print("STATISTICS")
print("="*60)
print("\nSleep Hours:")
print(f"  Mean: {cleaned_df['sleep_hours'].mean():.2f} hours")
print(f"  Std Dev: {cleaned_df['sleep_hours'].std():.2f} hours")

print("\nWork Hours:")
print(f"  Mean: {cleaned_df['work_hours'].mean():.2f} hours")
print(f"  Std Dev: {cleaned_df['work_hours'].std():.2f} hours")

# Step 8: Confirm file was saved successfully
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
