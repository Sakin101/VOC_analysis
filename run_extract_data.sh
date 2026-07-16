#!/usr/bin/env bash
# ============================================================
#  run_extract_data.sh  —  Run script for extact_data.py
#
#  Relabels VOC feature CSVs using each patient's HbA1c value
#  from the clinical Excel file.
#
#  Edit the variables below to configure your run, then:
#      chmod +x run_extract_data.sh
#      ./run_extract_data.sh
# ============================================================

# Directory containing sorted CSV feature files (required)
INPUT_DIR="metadata_sorted_hibac_us_sorted"

# Path to the clinical Excel file
EXCEL_FILE="Voc_list/Project Kathmandu Clinical Study 22APR26.xlsx"

# Output directory for relabelled files
# Leave empty to use the default: metadata_regression_hibac_us_<INPUT_DIR>
OUTPUT_DIR=""

# ============================================================
#  Run
# ============================================================
echo "Running HbA1c relabelling..."

if [ -n "$OUTPUT_DIR" ]; then
    python extact_data.py \
        --input-dir "$INPUT_DIR" \
        --excel-file "$EXCEL_FILE" \
        --output-dir "$OUTPUT_DIR"
else
    python extact_data.py \
        --input-dir "$INPUT_DIR" \
        --excel-file "$EXCEL_FILE"
fi

echo ""
echo "Done."
