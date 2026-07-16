import pandas as pd

# Load CSV files
file1 = "Endogenous\\Nepal_MAr26_area.xlsx_sorted_sample.csv"
file2 = "['Endogenous (host)']\\Nepal_MAr26_area.xlsx_sorted_sample.csv"

df1 = pd.read_csv(file1)
df2 = pd.read_csv(file2)

# Convert columns to sets
cols1 = set(df1.columns)
cols2 = set(df2.columns)

# Columns in file1 but not in file2
only_in_file1 = cols1 - cols2

# Columns in file2 but not in file1
only_in_file2 = cols2 - cols1

print("Columns in file1 but not in file2:")
for col in sorted(only_in_file1):
    print(col)

print("\nColumns in file2 but not in file1:")
for col in sorted(only_in_file2):
    print(col)