import pandas as pd
import os
import re

input_file="Nepal_MAr26_BackSubtract_Area_FinalCorr.xlsx"

def extract_key(name):
    match = re.search(r'([AB])_(pt\d+)', name, flags=re.IGNORECASE)
    if match:
        sample_type = match.group(1)
        patient_id = match.group(2)  
        return f"{patient_id}_{sample_type}".lower(
            
        )
    else:
        return name
    
    return patient_id + sample_type

def sort_dataset(input_file):
    sorted_folder = "sorted"
    output_path = os.path.join(
        sorted_folder,
        f"{input_file}_sorted_sample.csv"
    )
    input_file_path = os.path.join("orginal_file", input_file)
    os.makedirs(sorted_folder, exist_ok=True)
    df = pd.read_excel(input_file_path)
    if "sample" in df.columns:
        sample_col = "sample"
    else:
        sample_col = df.columns[0]
    first_row = df.iloc[[0]]
    rest = df.iloc[1:].copy()
    rest["sort_key"] = rest[sample_col].apply(extract_key)
    rest_sorted = rest.sort_values("sort_key")
    df_sorted = pd.concat([first_row, rest_sorted])
    df_sorted.to_csv(output_path, index=False)

files=os.listdir("orginal_file")