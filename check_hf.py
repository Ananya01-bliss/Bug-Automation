import pandas as pd

df = pd.read_csv("data/real_bug_reports.csv")
print("Unique Project values:", df["Project"].value_counts())
print("\nUnique Severity Label values:", df["Severity Label"].value_counts())
print("\nUnique Resolution Status values:", df["Resolution Status"].value_counts())
print("\nMissing values in each column:")
print(df.isnull().sum())
