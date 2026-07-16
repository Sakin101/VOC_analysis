#!/usr/bin/env bash
# ============================================================
#  run_extract_sample_a.sh  —  Run script for extract_data_sample_A.py
#
#  Relabels VOC feature CSVs using each patient's PPBS (post-prandial
#  blood sugar) value from the clinical Excel file.
#
#  Edit the variables below to configure your run, then:
#      chmod +x run_extract_sample_a.sh
#      ./run_extract_sample_a.sh
# ============================================================

# Directory containing sorted CSV feature files (required)
INPUT_DIR="['Endogenous (host)', 'Host\Microbiome']"

# Path to the clinical Excel file
EXCEL_FILE="Voc_list/Project Kathmandu Clinical Study 22APR26.xlsx"

# Output directory for relabelled files
# Leave empty to use the default: sample_b_<INPUT_DIR>
OUTPUT_DIR=""

# ============================================================
#  Run
# ============================================================
echo "Running PPBS relabelling..."

if [ -n "$OUTPUT_DIR" ]; then
    python extract_data_sample_A.py \
        --input-dir "$INPUT_DIR" \
        --excel-file "$EXCEL_FILE" \
        --output-dir "$OUTPUT_DIR"
else
    python extract_data_sample_A.py \
        --input-dir "$INPUT_DIR" \
        --excel-file "$EXCEL_FILE"
fi

echo ""
echo "Done."
