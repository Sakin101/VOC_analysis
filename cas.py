import pandas as pd
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

THIRD_FILE_PATH  = "Subtracted_Background_CAS\\Subtracted_Background_CAS\\Nepal_MAr26_BackSubtract_Area_FinalCorr-Classification.xlsx"  
THIRD_NAME_COL   = "Name"              
THIRD_CAS_COL    = "CAS"              
MASTER_FILE_PATH = "Voc_list\\Human-Endogenous_Microbiome_VOCs_MasterList.xlsx"
MASTER_NAME_COL  = "Compound"
MASTER_CAS_COL   = "CAS Number"              
MASTER_CLASS_COL = "Classification"
ENDO_LABEL       = ["Endogenous (host)"]
output_folder=f"{ENDO_LABEL}_may18"
df_master = pd.read_excel(MASTER_FILE_PATH, engine="openpyxl")
df_endo   = df_master[df_master[MASTER_CLASS_COL].isin(ENDO_LABEL)].copy()
cas_to_name_endo=dict(zip(df_endo[MASTER_CAS_COL], df_endo[MASTER_NAME_COL]))
endo_cas_set = set(df_endo[MASTER_CAS_COL].dropna())
print(f"Endogenous CAS numbers from master list: {len(endo_cas_set)}")
df_third = pd.read_excel(THIRD_FILE_PATH, engine="openpyxl")
df_third[THIRD_NAME_COL] = df_third[THIRD_NAME_COL].astype(str).str.strip()
name_to_cas = dict(zip(df_third[THIRD_NAME_COL], df_third[THIRD_CAS_COL]))
print(f"Name→CAS entries loaded from third file: {len(name_to_cas)}")
os.makedirs(output_folder, exist_ok=True)
files = os.listdir("sorted")

for file in files:
    df = pd.read_csv(os.path.join("sorted", file))
    first_col = df.columns[0]
    col_to_cas = {
    col: name_to_cas.get(col.strip(), "NOT_FOUND")
    for col in df.columns
    if col != first_col
}
    not_found_cols = [
    col for col in df.columns
    if col != first_col and name_to_cas.get(col.strip(), "NOT_FOUND") == "NOT_FOUND"
]
    #breakpoint()
    print(not_found_cols)
    print(col_to_cas)
    feature_cols = [col for col in df.columns if col != first_col and pd.Series([name_to_cas.get(col.strip(), "NOT_FOUND")]).iloc[0] in endo_cas_set]
    missing=[cas_to_name_endo.get(i) for i in list(endo_cas_set) if i not in name_to_cas.values()]
    print(missing)
    print(len(missing))
    #breakpoint()
    print(feature_cols)
    df_filtered = pd.concat([df[[first_col]], df[feature_cols]], axis=1)
    df_filtered.to_csv(os.path.join(output_folder, file), index=False)
    print(f"{file}: {len(feature_cols)} endogenous columns selected")