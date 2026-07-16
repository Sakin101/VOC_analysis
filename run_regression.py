"""
VOC HbA1c Regression Pipeline
==============================
Runs linear regression experiments to predict HbA1c values from VOC
spectral features across all preprocessing variants (Area, Height,
BackSubtract_Area, BackSubtract_Height) and both sample types (A = fasting,
B = post-prandial).

The patient-level train/test split is fixed once from a reference area file
and reused across all files to ensure a fair comparison.

Usage
-----
    python run_regression.py --data-dir <path_to_relabelled_csvs> [options]

Arguments
---------
    --data-dir       (required) Directory containing relabelled CSV files
                     (output of extact_data.py).
    --ref-file       CSV used to fix the patient split. Defaults to the first
                     area file found in --data-dir.
    --output-dir     Where to save the results CSV. Default: current directory.
    --normalization  Feature normalization method applied before regression.
                     Choices: tic, log_standard, minmax, max, none.
                     Default: log_standard.

Examples
--------
    python run_regression.py --data-dir metadata_regression_hibac_us_sorted

    python run_regression.py \\
        --data-dir metadata_regression_hibac_us_sorted \\
        --normalization minmax \\
        --output-dir regression_results
"""

import os
import argparse
import pandas as pd
from utils.split import prepare_datset
from utils.create_labels import *
from datetime import datetime
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler


NORMALIZATION = "log_standard"

def normalize_features(X_train: pd.DataFrame, X_test: pd.DataFrame, method: str):
    """
    Normalize features using the specified method.
    All scalers are FIT on train only, then applied to test (no leakage).

    Methods:
        tic           - Row-wise Total Ion Current: divide each row by its sum.
                        Standard in metabolomics/proteomics. Corrects for loading differences.
        log_standard  - log1p (handles zeros) then StandardScaler.
                        Best for linear regression on skewed abundance data.
        minmax        - Scale each feature to [0, 1]. Sensitive to outliers.
        max           - Divide each feature by its column max (your original idea).
                        Simple but outlier-sensitive.
        None          - No normalization.
    """
    if method is None:
        return X_train, X_test

    if method == "tic":
        train_sums = X_train.sum(axis=1).replace(0, np.nan)
        test_sums  = X_test.sum(axis=1).replace(0, np.nan)
        X_train = X_train.div(train_sums, axis=0).fillna(0)
        X_test  = X_test.div(test_sums,  axis=0).fillna(0)

    elif method == "log_standard":
        X_train = np.log1p(X_train)
        X_test  = np.log1p(X_test)
        scaler  = StandardScaler()
        X_train = pd.DataFrame(scaler.fit_transform(X_train), columns=X_train.columns)
        X_test  = pd.DataFrame(scaler.transform(X_test),      columns=X_test.columns)

    elif method == "minmax":
        scaler  = MinMaxScaler()
        X_train = pd.DataFrame(scaler.fit_transform(X_train), columns=X_train.columns)
        X_test  = pd.DataFrame(scaler.transform(X_test),      columns=X_test.columns)

    elif method == "max":
        col_max = X_train.max(axis=0).replace(0, np.nan)   # fit on train only
        X_train = X_train.div(col_max, axis=1).fillna(0)
        X_test  = X_test.div(col_max,  axis=1).fillna(0)

    else:
        raise ValueError(f"Unknown normalization method: '{method}'. "
                         f"Choose from: 'tic', 'log_standard', 'minmax', 'max', None")

    return X_train, X_test

def run_regression(train_patient, test_patient, df: pd.DataFrame,
                   sample_type: str, normalization: str = NORMALIZATION) -> dict:
    train_df = df[df["patient_id"].isin(train_patient) & (df["group"] == sample_type)].copy()
    test_df  = df[df["patient_id"].isin(test_patient)  & (df["group"] == sample_type)].copy()
    feature_cols = [c for c in df.columns if c not in (
        "patient_id", "group", "label", "hba1c_value",
        "filename", "file", "sample_type"
    )]

    X_train = train_df[feature_cols].select_dtypes(include=[np.number]).fillna(0)
    X_test  = test_df[feature_cols].select_dtypes(include=[np.number]).fillna(0)
    y_train = train_df["hba1c_value"].astype(float)
    y_test  = test_df["hba1c_value"].astype(float)
    train_mask = y_train.notna()
    test_mask  = y_test.notna()
    X_train, y_train = X_train[train_mask], y_train[train_mask]
    X_test,  y_test  = X_test[test_mask],   y_test[test_mask]
    if len(X_train) == 0 or len(X_test) == 0:
        return {
            "reg_rmse": np.nan, "reg_mae": np.nan,
            "reg_r2": np.nan, "reg_n_train": 0,
            "reg_n_test": 0,  "normalization": normalization
        }
    X_train, X_test = normalize_features(X_train, X_test, method=normalization)
    model = LinearRegression()
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    return {
        "reg_rmse":      np.sqrt(mean_squared_error(y_test, preds)),
        "reg_mae":       mean_absolute_error(y_test, preds),
        "reg_r2":        r2_score(y_test, preds),
        "reg_n_train":   len(y_train),
        "reg_n_test":    len(y_test),
        "normalization": normalization,
    }

def parse_args():
    parser = argparse.ArgumentParser(
        description="Run VOC HbA1c regression experiments.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--data-dir", required=True,
        help="Directory containing relabelled CSV files (output of extact_data.py).",
    )
    parser.add_argument(
        "--ref-file", default=None,
        help=(
            "CSV used to fix the patient-level train/test split. "
            "Defaults to the first area file found in --data-dir."
        ),
    )
    parser.add_argument(
        "--output-dir", default=".",
        help="Directory where the results CSV will be saved.",
    )
    parser.add_argument(
        "--normalization",
        default=NORMALIZATION,
        choices=["tic", "log_standard", "minmax", "max", "none"],
        help="Feature normalization method applied before regression.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    file_dir      = args.data_dir
    normalization = None if args.normalization == "none" else args.normalization

    files = os.listdir(file_dir)

    # Train/test split derived once from the reference file
    if args.ref_file:
        ref_path = args.ref_file
    else:
        area_files = [f for f in files if "area" in f.lower()]
        ref_path = os.path.join(file_dir, area_files[0] if area_files else files[0])

    ref_df = prepare_datset(ref_path)
    train_patient, test_patient = split_patient(df=ref_df, regression=True)

    all_results = []
    for file in files:
        df = prepare_datset(os.path.join(file_dir, file))

        df_A = df[df["group"] == "A"]
        df_B = df[df["group"] == "B"]
        # print("Patients only in A:", len(set(df_A["patient_id"]) - set(df_B["patient_id"])))
        # print("Patients only in B:", len(set(df_B["patient_id"]) - set(df_A["patient_id"])))
        for j in ["A", "B"]:
            result = run_regression(train_patient, test_patient, df=df,
                                    sample_type=j, normalization=normalization)
            result["file"]        = file
            result["sample_type"] = j
            all_results.append(result)

    results_df = pd.DataFrame(all_results)
    id_cols  = ["file", "sample_type"]
    val_cols = [c for c in results_df.columns if c not in id_cols]
    results_df = results_df[id_cols + val_cols]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs(args.output_dir, exist_ok=True)
    output_path = os.path.join(args.output_dir, f"results_regression_{timestamp}.csv")
    results_df.to_csv(output_path, index=False)
    print(f"\nResults saved to: {output_path}")
    print(results_df.to_string(index=False))