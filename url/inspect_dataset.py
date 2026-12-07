
import pandas as pd

# Read the downloaded CSV file
file_path = "url/dataset/PhiUSIIL_Phishing_URL_Dataset.csv"

print("Reading PhiUSIIL dataset...")

df = pd.read_csv(file_path)

# Inspect dataset information
print("\nDATASET SHAPE:")
print(df.shape)

print("\nCOLUMN NAMES:")
print(df.columns.tolist())

print("\nFIRST 5 ROWS:")
print(df.head())

print("\nDATA TYPES:")
print(df.dtypes)

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nLABEL COUNTS:")
if "label" in df.columns:
    print(df["label"].value_counts(dropna=False))
else:
    print("No column named 'label' found.")
