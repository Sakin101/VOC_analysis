#!/usr/bin/env bash
# ============================================================
#  run_regression.sh  —  Run script for run_regression.py
#
#  Predicts HbA1c values from VOC spectral features using
#  linear regression across all preprocessing variants.
#
#  Edit the variables below to configure your run, then:
#      chmod +x run_regression.sh
#      ./run_regression.sh
# ============================================================

# Directory containing relabelled CSV files (output of extact_data.py)
DATA_DIR="metadata_regression_hibac_us_metadata_sorted_hibac_us_sorted"

# Output directory for the results CSV
OUTPUT_DIR="results_regression"

# Normalization method: tic | log_standard | minmax | max | none
NORMALIZATION="log_standard"

# ============================================================
#  Run
# ============================================================
echo "Running VOC HbA1c regression pipeline..."
python run_regression.py \
    --data-dir "$DATA_DIR" \
    --output-dir "$OUTPUT_DIR" \
    --normalization "$NORMALIZATION"

echo ""
echo "Done. Results saved to: $OUTPUT_DIR"
