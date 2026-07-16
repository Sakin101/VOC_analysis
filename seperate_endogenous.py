import pandas as pd
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
def seperate_endogenous(df):
    features = (
    df[df["Classification"] == "Endogenous (host)"]["Compound"]
    .astype(str)
    .str.lower()
    .str.strip()
)
    return features
file_path = "Voc_list\\Human-Endogenous_Microbiome_VOCs_MasterList.xlsx"
df_excel = pd.read_excel(file_path, engine="openpyxl")
print(df_excel.head())
features=seperate_endogenous(df_excel)
files=os.listdir("sorted")
print(list(features.values))
for file in files:
    df=pd.read_csv(os.path.join("sorted",file))
    first_col=df.columns[0]
    feature_cols = [c for c in df.columns if c.lower().strip() in features.values]
    df = pd.concat([df[[first_col]], df[feature_cols]], axis=1)
    os.makedirs("Endogenous",exist_ok=True)
    df.to_csv(os.path.join("Endogenous",file),index=False)
    