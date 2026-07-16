#!/usr/bin/env bash
# ============================================================
#  run_pipeline.sh  —  Run script for pipeline.py
#
#  Edit the variables below to configure your run, then:
#      chmod +x run_pipeline.sh
#      ./run_pipeline.sh
# ============================================================

# Path to the directory containing sorted CSV feature files (required)
DATA_DIR="metadata_sorted_hibac_us_sorted"

# Directory where results CSV will be saved
OUTPUT_DIR="results"

# Tasks to run (space-separated). Remove any you don't need.
# Choices: pred_vs_t2  pred_vs_others  healthy_vs_others  healthy_vs_t2dm  healthy_vs_prediabetic
TASKS="pred_vs_t2 pred_vs_others healthy_vs_others healthy_vs_t2dm healthy_vs_prediabetic"

# Random Forest hyperparameters
N_ESTIMATORS=100
TEST_SIZE=0.2
RANDOM_STATE=42

# Uncomment the line below to enable background-subtraction mode
# SUBTRACT="--subtract"
SUBTRACT=""

# ============================================================
#  Run
# ============================================================
echo "Running VOC classification pipeline..."
python pipeline.py \
    --data-dir "$DATA_DIR" \
    --output-dir "$OUTPUT_DIR" \
    --tasks $TASKS \
    --n-estimators $N_ESTIMATORS \
    --test-size $TEST_SIZE \
    --random-state $RANDOM_STATE \
    $SUBTRACT

echo ""
echo "Done. Results saved to: $OUTPUT_DIR"
