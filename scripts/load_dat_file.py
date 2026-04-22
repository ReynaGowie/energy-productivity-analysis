"""
Load and explore the ATUS .dat file
This script loads the ATUS 2003-24 Activity Summary file and displays basic information.
Uses pandas for efficient data analysis.
"""

import pandas as pd
import os

# Step 1: Define the file path
# Note: The actual file is in atussum-0324 folder (with hyphen)
file_path = "data/raw/atussum-0324/atussum_0324.dat"

# Convert to absolute path for reliability
file_path = os.path.abspath(file_path)

print(f"Loading file from: {file_path}")
print(f"File exists: {os.path.exists(file_path)}")
print()

# Step 2: Load the file using pandas.read_csv with explicit comma delimiter
# The .dat file is comma-separated, not fixed-width
try:
    # First try with default UTF-8 encoding
    df = pd.read_csv(file_path, delimiter=",")
    print("✓ Successfully loaded with UTF-8 encoding")
except UnicodeDecodeError:
    # If UTF-8 fails, try latin-1 encoding (common for older data files)
    print("UTF-8 encoding failed, trying latin-1 encoding...")
    df = pd.read_csv(file_path, delimiter=",", encoding="latin-1")
    print("✓ Successfully loaded with latin-1 encoding")

# Step 3: Check if parsing succeeded
if df.shape[1] == 1:
    print("\n⚠ WARNING: Dataframe has only 1 column. Parsing likely failed.")
    print("The file may not be comma-delimited or has formatting issues.")
else:
    print(f"✓ Successfully parsed {df.shape[1]} columns")

# Step 3: Display basic information
print("\n" + "="*60)
print("DATASET OVERVIEW")
print("="*60)

print(f"\nShape: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

# Step 4: Display column names
print("\n" + "="*60)
print("COLUMN NAMES")
print("="*60)
print(f"Total columns: {len(df.columns)}")
print("\nFirst 20 column names:")
for i, col in enumerate(df.columns[:20], 1):
    print(f"  {i:3d}. {col}")

if len(df.columns) > 20:
    print(f"\n... and {len(df.columns) - 20} more columns")

# Step 5: Display first 5 rows
print("\n" + "="*60)
print("FIRST 5 ROWS")
print("="*60)
print(df.head())

# Step 6: Display basic info
print("\n" + "="*60)
print("DATAFRAME INFO")
print("="*60)
print(df.info())

# Step 7: Display basic statistics for numeric columns
print("\n" + "="*60)
print("BASIC STATISTICS (Numeric Columns)")
print("="*60)
print(df.describe())

# Step 8: Search for columns related to sleep, work, employment, and time
print("\n" + "="*60)
print("SEARCHING FOR RELEVANT COLUMNS")
print("="*60)

keywords = ["sleep", "work", "wrk", "emp", "time"]
found_columns = {}

for keyword in keywords:
    # Find columns containing the keyword (case-insensitive)
    matching_cols = [col for col in df.columns if keyword.lower() in col.lower()]
    if matching_cols:
        found_columns[keyword] = matching_cols

if found_columns:
    print("\nFound columns matching keywords:")
    for keyword, cols in found_columns.items():
        print(f"\nKeyword '{keyword}':")
        for col in cols:
            print(f"  - {col}")
            # Print first 5 non-null values
            sample_values = df[col].dropna().head(5).tolist()
            print(f"    Sample values: {sample_values}")
else:
    print("\nNo columns found containing the keywords: sleep, work, wrk, emp, time")
    print("\nNote: ATUS uses activity codes (t010101, t010102, etc.) to represent time spent.")
    print("These codes correspond to specific activities defined in the ATUS Coding Lexicon.")
    print("For example, activity codes starting with '01' are for personal care, which includes sleep.")
