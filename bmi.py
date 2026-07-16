import os
import pandas as pd

from pipeline import prepare_datset
from utils.split import extract_patient_id

FILE_PATH = "Voc_list\\Project Kathmandu Clinical Study 22APR26.xlsx"

PATIENT_COLUMN = ("Unnamed: 2_level_0", "Patient Number")

AGE_COLUMN = ("Unnamed: 9_level_0","Age")
WEIGHT_COLUMN = ("Unnamed: 11_level_0","Weight (kg)")
HEIGHT_COLUMN=("Unnamed: 12_level_0","Height (cm)"),

def clean_patient_column(series: pd.Series) -> pd.Series:
    """
    Clean patient IDs from Excel.
    """

    cleaned = (
        series.astype(str)
        .str.replace("\xa0", "", regex=False)
        .str.strip()
    )

    invalid_mask = (
        cleaned.eq("")
        | cleaned.str.lower().eq("nan")
        | cleaned.str.lower().eq("room air")
    )

    cleaned[invalid_mask] = pd.NA

    return cleaned


def load_patient_list(csv_path: str) -> list:
    """
    Load processed dataset and extract patient IDs.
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
    Keep only patients that exist in the CSV dataset.
    """

    cleaned_patient_ids = clean_patient_column(data[patient_column])

    cleaned_patient_ids = (
        "pt"
        + cleaned_patient_ids.astype(str)
        .str.replace("*", "", regex=False)
    )

    cleaned_patient_ids = (
        cleaned_patient_ids
        .astype(str)
        .str.lower()
    )

    patient_list = [str(p).lower() for p in patient_list]

    valid_mask = (
        cleaned_patient_ids.notna()
        & cleaned_patient_ids.isin(patient_list)
    )

    filtered_data = data[valid_mask].copy()

    filtered_data[patient_column] = cleaned_patient_ids[valid_mask]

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

    missing_in_data = sorted(
        set(patient_list_norm) - set(excel_ids)
    )

    print("\nPatient IDs in patient_list but NOT in Excel:")
    print(missing_in_data)
    print("Count:", len(missing_in_data))

    filtered_data.reset_index(drop=True, inplace=True)

    return filtered_data


def create_dataset_with_metadata(
    csv_file: str,
    excel_data: pd.DataFrame,
    output_path: str,
):
    """
    Add age and weight columns to the CSV.
    """

    df = pd.read_csv(csv_file)

    file_col = df.columns[0]

    # Extract patient ID from filename
    df["patient_id"] = (
        df[file_col]
        .apply(extract_patient_id)
        .astype(str)
        .str.strip()
        .str.lower()
    )

    excel = excel_data.copy()

    excel["patient_id"] = (
        excel[PATIENT_COLUMN]
        .astype(str)
        .str.replace("\xa0", "", regex=False)
        .str.strip()
        .str.lower()
    )
    #breakpoint()
    metadata = excel[
        [
            ("patient_id",""),
            AGE_COLUMN,
            WEIGHT_COLUMN,
        ]
    ].copy()

    metadata.columns = [
        "patient_id",
        "age",
        "weight",
    ]

    df = df.merge(
        metadata,
        on="patient_id",
        how="left",
    )

    print(
        f"{os.path.basename(csv_file)}: "
        f"{df['age'].isna().sum()} missing ages, "
        f"{df['weight'].isna().sum()} missing weights"
    )
    missing_age_rows = df[df["age"].isna()]

    if not missing_age_rows.empty:
        print("\nRows with missing ages:")
        print(missing_age_rows)



    df.drop(columns=["patient_id"], inplace=True)

    df.to_csv(output_path, index=False)

    return df


def main():

    input_folder = "sorted_hibac_us_['Endogenous (host)']"

    output_folder = f"metadata_{input_folder}"

    os.makedirs(output_folder, exist_ok=True)

    files = [
        f for f in os.listdir(input_folder)
        if f.endswith(".csv")
    ]

    excel_data = load_excel_data(FILE_PATH)
    #breakpoint()
    for file in files:

        csv_path = os.path.join(input_folder, file)

        patient_list = load_patient_list(csv_path)

        filtered_excel = filter_valid_patients(
            data=excel_data,
            patient_column=PATIENT_COLUMN,
            patient_list=patient_list,
        )

        output_path = os.path.join(
            output_folder,
            file,
        )

        create_dataset_with_metadata(
            csv_file=csv_path,
            excel_data=filtered_excel,
            output_path=output_path,
        )

        print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()