"""
Extract and Relabel Dataset using HbA1c Values
================================================
Reads sorted VOC feature CSV files and relabels each sample using
the patient's HbA1c value from the clinical Excel file.

Labeling thresholds (HbA1c %):
    < 5.7   → healthy
    5.7–6.4 → prediabetic
    > 6.4   → t2dm

Usage
-----
    python extact_data.py --input-dir <folder> [options]

Arguments
---------
    --input-dir    Directory containing sorted CSV feature files.
                   Default: metadata_sorted_hibac_us_sorted
    --excel-file   Path to the clinical Excel file with HbA1c values.
                   Default: Voc_list/Project Kathmandu Clinical Study 22APR26.xlsx
    --output-dir   Directory to save relabelled CSV files.
                   Default: metadata_regression_hibac_us_<input-dir>

Examples
--------
    python extact_data.py --input-dir metadata_sorted_hibac_us_sorted

    python extact_data.py \\
        --input-dir metadata_sorted_hibac_us_sorted \\
        --excel-file "Voc_list/Project Kathmandu Clinical Study 22APR26.xlsx" \\
        --output-dir my_regression_data
"""

import re
import os
import argparse
import numpy as np
import pandas as pd
from pipeline import prepare_datset
from utils.split import extract_patient_id

FILE_PATH = "Voc_list\\Project Kathmandu Clinical Study 22APR26.xlsx"
LOAD_DATA = "sorted\\Nepal_MAr26_area.xlsx_sorted_sample.csv"

PATIENT_COLUMN = ("Unnamed: 2_level_0", "Patient Number")
HBA1C_COLUMN = ("HbA1c TEST", "HbA1c Value")

def hbA1c_to_label(hba1c):
    print(hba1c)
    try:
        val = float(hba1c)
    except:
        return np.nan
    
    #breakpoint()
    if val < 5.7:
        return "healthy"
    elif val <= 6.4:
        return "prediabetic"
    else:
        return "t2dm"
def create_labeled_dataset(csv_file, excel_data, output_path):
    df=pd.read_csv(csv_file)
    file_col = df.columns[0]
    df["patient_id"] = df[file_col].apply(extract_patient_id)
    df["patient_id"] = df["patient_id"].astype(str).str.lower()
    excel = excel_data.copy()
    excel_pat_col = ("Unnamed: 2_level_0", "Patient Number")
    excel["patient_id"] = (
        excel[excel_pat_col]
        .astype(str)
        .str.replace("\xa0", "", regex=False)
        .str.strip()
        .str.lower()
    )
    excel["hba1c"] = excel[("HbA1c TEST", "HbA1c Value")]
    #breakpoint()
    hba1c_map = excel.set_index("patient_id")["hba1c"].to_dict()
    df["hba1c"] = df["patient_id"].map(hba1c_map)
    #breakpoint()
    df["new_label"] = df["hba1c"].apply(hbA1c_to_label)
    def replace_label(filename, new_label):
        return re.sub(r"(healthy|t2dm|prediabetic)", str(new_label), str(filename))
    df[file_col] = df.apply(
        lambda row: replace_label(row[file_col], row["new_label"]),
        axis=1
    )
    df.rename(columns={"hba1c": "hba1c_value"}, inplace=True)
    df.drop(columns=["patient_id", "new_label"], inplace=True)
    df.to_csv(output_path, index=False)

    return df



def clean_patient_column(series: pd.Series) -> pd.Series:
    """
    Clean patient ID column by:
    - removing non-breaking spaces
    - stripping whitespace
    - converting invalid values to NaN
    """
    
    cleaned = (
        series.astype(str)
        .str.replace("\xa0", "", regex=False)
        .str.strip()
    )

    invalid_mask = (
        cleaned.eq("") |
        cleaned.str.lower().eq("nan") |
        cleaned.str.lower().eq("room air")
    )

    cleaned[invalid_mask] = pd.NA

    return cleaned


def load_patient_list(csv_path: str) -> list:
    """
    Load processed patient dataset and return patient_id list.
    """
    
    patient_df = prepare_datset(csv_path)

    patient_list = (
        patient_df["patient_id"]
        .astype(str)
        .str.strip()
        .tolist()
    )

    return patient_list


def load_excel_data(excel_path: str) -> pd.DataFrame:
    """
    Load Excel file with multi-level headers.
    """
    
    return pd.read_excel(excel_path, header=[0, 1])


def filter_valid_patients(
    data: pd.DataFrame,
    patient_column: tuple,
    patient_list: list
) -> pd.DataFrame:
    """
    Keep rows where:
    - patient ID is valid
    - patient ID exists in patient_list
    """

    cleaned_patient_ids = clean_patient_column(data[patient_column])
    cleaned_patient_ids = "Pt" + cleaned_patient_ids.astype(str).replace("*",'')
    cleaned_patient_ids = cleaned_patient_ids.astype(str).str.lower()
    patient_list = [str(p).lower() for p in patient_list]
    #breakpoint()
    filtered_data = data[
        cleaned_patient_ids.notna() &
        cleaned_patient_ids.isin(patient_list)
    ].copy()
    filtered_data[patient_column] = cleaned_patient_ids[
        cleaned_patient_ids.notna() &
        cleaned_patient_ids.isin(patient_list)
    ]
    #breakpoint()
    # Normalize both sides first (IMPORTANT)
    excel_ids = (
    cleaned_patient_ids
    .dropna()
    .astype(str)
    .str.strip()
    .unique()
)

    patient_list_norm = (
    pd.Series(patient_list)
    .astype(str)
    .str.strip()
    .unique()
)

    excel_set = set(excel_ids)
    patient_set = set(patient_list_norm)
    missing_in_data = sorted(patient_set - excel_set)
    print("Patient IDs in patient_list but NOT in data:")
    print(missing_in_data)
    print("Count:", len(missing_in_data))
    filtered_data.reset_index(drop=True, inplace=True)
    return filtered_data

def parse_args():
    parser = argparse.ArgumentParser(
        description="Relabel VOC feature CSVs using patient HbA1c values from a clinical Excel file.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--input-dir", default="metadata_sorted_hibac_us_sorted",
        help="Directory containing sorted CSV feature files.",
    )
    parser.add_argument(
        "--excel-file", default=FILE_PATH,
        help="Path to the clinical Excel file containing HbA1c values.",
    )
    parser.add_argument(
        "--output-dir", default=None,
        help=(
            "Directory to save relabelled CSV files. "
            "Defaults to metadata_regression_hibac_us_<input-dir>."
        ),
    )
    return parser.parse_args()


def main():
    args = parse_args()
    input_folder = args.input_dir
    excel_path   = args.excel_file
    output_folder = args.output_dir or f"metadata_regression_hibac_us_{input_folder}"

    files = os.listdir(input_folder)
    for file in files:
        patient_list = load_patient_list(f"{input_folder}//{file}")
        data = load_excel_data(excel_path)
        data = filter_valid_patients(
            data=data,
            patient_column=PATIENT_COLUMN,
            patient_list=patient_list
        )
        csv_path = f"{input_folder}//{file}"
        os.makedirs(output_folder, exist_ok=True)
        output_path = f"{output_folder}//{file}"
        create_labeled_dataset(
            csv_file=csv_path,
            excel_data=data,
            output_path=output_path
        )
        print("Saved updated dataset.")

if __name__ == "__main__":
    main()