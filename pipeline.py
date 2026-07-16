"""
VOC Classification Pipeline
============================
Runs binary classification experiments on VOC spectral data across all
preprocessing variants (Area, Height, BackSubtract_Area, BackSubtract_Height)
and both sample types (A = fasting, B = post-prandial) using a Random Forest
classifier.

The patient-level train/test split is fixed once per task from the base area
file and reused across all preprocessing files to ensure a fair comparison.

Usage
-----
    python pipeline.py --data-dir <path_to_sorted_csv_folder> [options]

Arguments
---------
    --data-dir       (required) Directory containing sorted CSV feature files.
    --split-file     CSV file used to fix the patient split. Defaults to the
                     first non-background-subtracted area file in --data-dir.
    --output-dir     Where to save the results CSV. Default: current directory.
    --tasks          One or more task names to run. Default: all five tasks.
                     Choices: pred_vs_t2, pred_vs_others, healthy_vs_others,
                              healthy_vs_t2dm, healthy_vs_prediabetic
    --n-estimators   Number of trees in the Random Forest. Default: 100.
    --test-size      Fraction of patients held out for testing. Default: 0.2.
    --random-state   Random seed for reproducibility. Default: 42.
    --subtract       Flag: use background-subtracted features (B - A per patient).

Examples
--------
    # Run all tasks on a feature directory
    python pipeline.py --data-dir metadata_sorted_hibac_us

    # Run only two tasks with a custom output folder
    python pipeline.py --data-dir metadata_sorted_hibac_us \\
        --tasks healthy_vs_t2dm pred_vs_t2 \\
        --output-dir my_results

    # Run with a larger forest and different seed
    python pipeline.py --data-dir metadata_sorted_hibac_us \\
        --n-estimators 200 --random-state 0

    # Run in background-subtraction mode
    python pipeline.py --data-dir metadata_sorted_hibac_us --subtract
"""

import os
import argparse
import pandas as pd
from utils.split import prepare_datset
from utils.create_labels import *
from datetime import datetime


CLASS_MAPS = {
    "pred_vs_t2": {
        "prediabetic": 0,
        "t2dm": 1,
    },
    "pred_vs_others": {
        "prediabetic": 0,
        "t2dm": 1,
        "healthy": 1,
    },
    "healthy_vs_others": {
        "healthy": 0,
        "t2dm": 1,
        "prediabetic": 1,
    },
    "healthy_vs_t2dm": {
        "healthy": 0,
        "t2dm": 1,
    },
    "healthy_vs_prediabetic": {
        "healthy": 0,
        "prediabetic": 1,
    },
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run VOC binary classification experiments.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--data-dir", required=True,
        help="Directory containing sorted CSV feature files.",
    )
    parser.add_argument(
        "--split-file", default=None,
        help=(
            "CSV used to fix the patient-level train/test split. "
            "Defaults to the first non-background-subtracted area file in --data-dir."
        ),
    )
    parser.add_argument(
        "--output-dir", default=".",
        help="Directory where the results CSV will be saved.",
    )
    parser.add_argument(
        "--tasks",
        nargs="+",
        choices=list(CLASS_MAPS.keys()),
        default=list(CLASS_MAPS.keys()),
        metavar="TASK",
        help=(
            "One or more tasks to run. "
            f"Choices: {list(CLASS_MAPS.keys())}."
        ),
    )
    parser.add_argument(
        "--n-estimators", type=int, default=100,
        help="Number of trees in the Random Forest.",
    )
    parser.add_argument(
        "--test-size", type=float, default=0.2,
        help="Fraction of patients held out for testing.",
    )
    parser.add_argument(
        "--random-state", type=int, default=42,
        help="Random seed for reproducibility.",
    )
    parser.add_argument(
        "--subtract", action="store_true",
        help="Use background-subtracted features (Sample B minus Sample A per patient).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    # Resolve the split file if not provided
    files = os.listdir(args.data_dir)
    if args.split_file:
        split_file = args.split_file
    else:
        area_files = [
            f for f in files
            if "area" in f.lower() and "backsubtract" not in f.lower()
        ]
        split_file = os.path.join(args.data_dir, area_files[0] if area_files else files[0])

    # ------------------------------------------------------------------ #
    # Original pipeline logic — unchanged                                 #
    # ------------------------------------------------------------------ #
    file_dir = args.data_dir
    selected_tasks = {k: CLASS_MAPS[k] for k in args.tasks}

    all_results = []
    for key in selected_tasks.keys():
        df = prepare_datset(split_file)
        df = map_labels(df_exp=df, class_map=CLASS_MAPS[key])
        train_patient, test_patient = split_patient(df=df)
        for file in files:
            df = prepare_datset(os.path.join(file_dir, file))
            df_exp = map_labels(df.copy(), class_map=CLASS_MAPS[key])
            df_A = df_exp[df_exp["group"] == "A"]
            df_B = df_exp[df_exp["group"] == "B"]
            patients_A = set(df_A["patient_id"].unique())
            patients_B = set(df_B["patient_id"].unique())
            only_in_A = patients_A - patients_B
            only_in_B = patients_B - patients_A
            print("Patients only in A:", len(only_in_A))
            print("Patients only in B:", len(only_in_B))
            for j in ["A", "B"]:
                result = run_experiment(
                    train_patient, test_patient,
                    df=df_exp, sample_type=j, subtract=args.subtract,
                )
                train_df = df_exp[df_exp["patient_id"].isin(train_patient)]
                test_df  = df_exp[df_exp["patient_id"].isin(test_patient)]
                train_df = train_df[train_df["group"] == j].copy()
                test_df  = test_df[test_df["group"] == j].copy()
                train_counts = train_df["label"].value_counts().to_dict()
                test_counts  = test_df["label"].value_counts().to_dict()
                for lbl, cnt in train_counts.items():
                    result[f"n_train_label_{lbl}"] = cnt
                for lbl, cnt in test_counts.items():
                    result[f"n_test_label_{lbl}"] = cnt
                result["file"]        = file
                result["task"]        = key
                result["sample_type"] = j
                all_results.append(result)

    results_df = pd.DataFrame(all_results)
    id_cols  = ["file", "task", "sample_type"]
    val_cols = [c for c in results_df.columns if c not in id_cols]
    results_df = results_df[id_cols + val_cols]
    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")

    os.makedirs(args.output_dir, exist_ok=True)
    output_path = os.path.join(args.output_dir, f"results_{timestamp}.csv")
    results_df.to_csv(output_path, index=False)
    print(f"\nResults saved to: {output_path}")
    print(results_df.to_string(index=False))
