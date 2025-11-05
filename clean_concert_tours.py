import pandas as pd
import numpy as np
import re

print("=" * 60)
print("CONCERT TOURS DATA CLEANING SCRIPT")
print("=" * 60)

# Load the messy data
df = pd.read_csv('my_file (1).csv')

# Fix column names - replace non-breaking spaces with regular spaces
df.columns = df.columns.str.replace('\xa0', ' ')

print("\n📊 ORIGINAL DATA OVERVIEW")
print("-" * 60)
print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"\nColumns: {list(df.columns)}")
print(f"\nFirst 3 rows:")
print(df.head(3))
print(f"\nData types:\n{df.dtypes}")

# Create a copy for comparison
df_original = df.copy()

# ============================================
# CLEANING OPERATIONS
# ============================================

print("\n\n🧹 STARTING CLEANING PROCESS...")
print("-" * 60)

# 1. Remove special characters from tour titles (†, ‡, *)
print("\n1. Cleaning tour titles...")
df['Tour title'] = df['Tour title'].str.replace('†', '', regex=False)
df['Tour title'] = df['Tour title'].str.replace('‡', '', regex=False)
df['Tour title'] = df['Tour title'].str.replace('*', '', regex=False)
df['Tour title'] = df['Tour title'].str.strip()
print(f"   ✓ Removed special markers from tour titles")

# 2. Remove reference brackets from all columns
print("\n2. Removing reference markers...")
for col in df.columns:
    if df[col].dtype == 'object':
        # Remove [1], [a], [2][3], etc.
        df[col] = df[col].astype(str).str.replace(r'\[.*?\]', '', regex=True)
        df[col] = df[col].str.strip()
print(f"   ✓ Cleaned reference markers from all text columns")

# 3. Clean and convert monetary values
print("\n3. Converting financial data to numbers...")

def clean_money(value):
    """Convert $780,000,000 to 780000000"""
    if pd.isna(value) or value == '' or value == 'nan':
        return np.nan
    # Remove $, commas, and quotes
    cleaned = str(value).replace('$', '').replace(',', '').replace('"', '').strip()
    try:
        return float(cleaned)
    except:
        return np.nan

df['Actual gross'] = df['Actual gross'].apply(clean_money)
df['Adjusted gross (in 2022 dollars)'] = df['Adjusted gross (in 2022 dollars)'].apply(clean_money)
df['Average gross'] = df['Average gross'].apply(clean_money)
print(f"   ✓ Converted all monetary values to numeric format")

# 4. Convert 'Shows' to integer
print("\n4. Converting 'Shows' to integer...")
df['Shows'] = pd.to_numeric(df['Shows'], errors='coerce').astype('Int64')
print(f"   ✓ Shows column converted to integer")

# 5. Handle missing values in Peak columns
print("\n5. Handling missing peak values...")
df['Peak'] = pd.to_numeric(df['Peak'], errors='coerce').astype('Int64')
df['All Time Peak'] = pd.to_numeric(df['All Time Peak'], errors='coerce').astype('Int64')
missing_peaks = df['Peak'].isna().sum()
print(f"   ✓ Found {missing_peaks} tours without current peak ranking")

# 6. Standardize Year(s) column
print("\n6. Cleaning year ranges...")
df['Year(s)'] = df['Year(s)'].str.strip()
# Create separate start and end year columns for easier analysis
df['Start Year'] = pd.to_numeric(df['Year(s)'].str.extract(r'(\d{4})', expand=False), errors='coerce').astype('Int64')
df['End Year'] = pd.to_numeric(df['Year(s)'].str.extract(r'–(\d{4})', expand=False), errors='coerce')
df['End Year'] = df['End Year'].fillna(df['Start Year']).astype('Int64')
print(f"   ✓ Split year ranges into Start Year and End Year columns")

# 7. Clean artist names
print("\n7. Standardizing artist names...")
df['Artist'] = df['Artist'].str.strip()
print(f"   ✓ Cleaned whitespace from artist names")

# 8. Remove duplicate rows if any
print("\n8. Checking for duplicates...")
duplicates = df.duplicated().sum()
if duplicates > 0:
    df = df.drop_duplicates()
    print(f"   ✓ Removed {duplicates} duplicate rows")
else:
    print(f"   ✓ No duplicates found")

# 9. Sort by actual gross (highest to lowest)
print("\n9. Sorting by revenue...")
df = df.sort_values('Actual gross', ascending=False).reset_index(drop=True)
df['Rank'] = range(1, len(df) + 1)
print(f"   ✓ Re-ranked tours by actual gross revenue")

# ============================================
# GENERATE CLEANING REPORT
# ============================================

print("\n\n📈 CLEANING SUMMARY")
print("=" * 60)

print(f"\nRows before: {len(df_original)}")
print(f"Rows after: {len(df)}")
print(f"Rows removed: {len(df_original) - len(df)}")

print(f"\nMissing values before cleaning:")
print(df_original.isnull().sum())

print(f"\nMissing values after cleaning:")
print(df.isnull().sum())

print(f"\n💰 Revenue Statistics (Actual Gross):")
print(f"   Highest: ${df['Actual gross'].max():,.0f}")
print(f"   Lowest: ${df['Actual gross'].min():,.0f}")
print(f"   Average: ${df['Actual gross'].mean():,.0f}")

print(f"\n🎤 Top 5 Tours by Revenue:")
print(df[['Rank', 'Artist', 'Tour title', 'Actual gross']].head())

# ============================================
# EXPORT CLEANED DATA
# ============================================

print("\n\n💾 EXPORTING CLEANED DATA...")
print("-" * 60)

# Export cleaned data
df.to_csv('cleaned_concert_tours.csv', index=False)
print("✓ Saved: cleaned_concert_tours.csv")

# Export a version optimized for analysis (no Ref column)
df_analysis = df.drop(columns=['Ref'], errors='ignore')
df_analysis.to_csv('concert_tours_analysis_ready.csv', index=False)
print("✓ Saved: concert_tours_analysis_ready.csv")

# Create a data quality report
with open('cleaning_report.txt', 'w') as f:
    f.write("CONCERT TOURS DATA CLEANING REPORT\n")
    f.write("=" * 60 + "\n\n")
    f.write(f"Original rows: {len(df_original)}\n")
    f.write(f"Cleaned rows: {len(df)}\n")
    f.write(f"Data quality improvement: {((1 - df.isnull().sum().sum() / df_original.isnull().sum().sum()) * 100):.1f}%\n\n")
    f.write("Issues Fixed:\n")
    f.write("- Removed special characters from tour titles\n")
    f.write("- Converted monetary values to numeric format\n")
    f.write("- Standardized year ranges\n")
    f.write("- Cleaned reference markers\n")
    f.write("- Handled missing values\n")
    f.write("- Sorted and re-ranked data\n")

print("✓ Saved: cleaning_report.txt")

print("\n\n✅ CLEANING COMPLETE!")
print("=" * 60)
print("\nYour cleaned files are ready to use!")
print("\nNext steps:")
print("1. Review 'cleaned_concert_tours.csv'")
print("2. Use 'concert_tours_analysis_ready.csv' for analysis")
print("3. Check 'cleaning_report.txt' for details")