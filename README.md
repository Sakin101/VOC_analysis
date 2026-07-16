# VOC Spectral Analysis — Diabetes Classification & Regression

Analysis of Volatile Organic Compound (VOC) spectral data for non-invasive diabetes detection. The pipeline covers data relabelling, binary classification, and HbA1c regression.

---

## Setup

```bash
pip install pandas numpy scikit-learn openpyxl fpdf2
```

All scripts assume you are running from the project root directory.

---

## Pipeline Overview

The typical order of execution is:

```
extact_data.py            ← relabel CSVs using HbA1c values
extract_data_sample_A.py  ← relabel CSVs using PPBS values (alternative)
        ↓
pipeline.py               ← binary classification (5 tasks)
run_regression.py         ← HbA1c regression
```

---

## Run Scripts

Each `.sh` script wraps a Python script with sensible defaults. Edit the variables at the top of the script to change paths or settings, then run it.

### 1. `run_extract_data.sh` — Relabel using HbA1c

Runs `extact_data.py`. Reads sorted VOC feature CSVs and relabels each sample using the patient's HbA1c value from the clinical Excel file.

**Labeling thresholds (HbA1c %):**

| Value      | Label       |
|------------|-------------|
| < 5.7      | healthy     |
| 5.7 – 6.4  | prediabetic |
| > 6.4      | t2dm        |

```bash
chmod +x run_extract_data.sh
./run_extract_data.sh
```

**Key variables to edit:**

| Variable     | Default | Description |
|--------------|---------|-------------|
| `INPUT_DIR`  | `metadata_sorted_hibac_us_sorted` | Folder containing sorted CSVs |
| `EXCEL_FILE` | `Voc_list/Project Kathmandu Clinical Study 22APR26.xlsx` | Clinical data file |
| `OUTPUT_DIR` | *(auto)* `metadata_regression_hibac_us_<INPUT_DIR>` | Where relabelled CSVs are saved |

**Or run directly:**

```bash
python extact_data.py --input-dir metadata_sorted_hibac_us_sorted
python extact_data.py --help
```

---

### 2. `run_extract_sample_a.sh` — Relabel using PPBS (Sample B)

Runs `extract_data_sample_A.py`. Same as above but uses post-prandial blood sugar (PPBS) from Sample B instead of HbA1c.

**Labeling thresholds (PPBS, mg/dL):**

| Value      | Label       |
|------------|-------------|
| < 140      | healthy     |
| 140 – 199  | prediabetic |
| > 199      | t2dm        |

```bash
chmod +x run_extract_sample_a.sh
./run_extract_sample_a.sh
```

**Key variables to edit:**

| Variable     | Default | Description |
|--------------|---------|-------------|
| `INPUT_DIR`  | `['Endogenous (host)', 'Host\Microbiome']` | Folder containing sorted CSVs |
| `EXCEL_FILE` | `Voc_list/Project Kathmandu Clinical Study 22APR26.xlsx` | Clinical data file |
| `OUTPUT_DIR` | *(auto)* `sample_b_<INPUT_DIR>` | Where relabelled CSVs are saved |

**Or run directly:**

```bash
python extract_data_sample_A.py --input-dir "['Endogenous (host)', 'Host\Microbiome']"
python extract_data_sample_A.py --help
```

---

### 3. `run_pipeline.sh` — Binary Classification

Runs `pipeline.py`. Trains a Random Forest classifier on VOC features for five binary tasks and saves metrics to a timestamped CSV.

**Classification tasks:**

| Task                     | Class 0     | Class 1            |
|--------------------------|-------------|--------------------|
| `pred_vs_t2`             | prediabetic | t2dm               |
| `pred_vs_others`         | prediabetic | healthy + t2dm     |
| `healthy_vs_others`      | healthy     | prediabetic + t2dm |
| `healthy_vs_t2dm`        | healthy     | t2dm               |
| `healthy_vs_prediabetic` | healthy     | prediabetic        |

```bash
chmod +x run_pipeline.sh
./run_pipeline.sh
```

**Key variables to edit:**

| Variable       | Default | Description |
|----------------|---------|-------------|
| `DATA_DIR`     | `metadata_sorted_hibac_us_sorted` | Folder containing sorted feature CSVs |
| `OUTPUT_DIR`   | `results` | Where results CSV is saved |
| `TASKS`        | all five tasks | Space-separated list of tasks to run |
| `N_ESTIMATORS` | `100` | Number of trees in Random Forest |
| `TEST_SIZE`    | `0.2` | Fraction of patients held out for test |
| `RANDOM_STATE` | `42` | Random seed |
| `SUBTRACT`     | *(empty)* | Set to `--subtract` to enable BackSubtract mode |

**Or run directly:**

```bash
python pipeline.py --data-dir metadata_sorted_hibac_us_sorted
python pipeline.py --data-dir metadata_sorted_hibac_us_sorted --tasks healthy_vs_t2dm pred_vs_t2
python pipeline.py --help
```

---

### 4. `run_regression.sh` — HbA1c Regression

Runs `run_regression.py`. Trains a Linear Regression model to predict HbA1c values from VOC features. Requires relabelled CSVs from `extact_data.py` as input.

```bash
chmod +x run_regression.sh
./run_regression.sh
```

**Key variables to edit:**

| Variable        | Default | Description |
|-----------------|---------|-------------|
| `DATA_DIR`      | `metadata_regression_hibac_us_metadata_sorted_hibac_us_sorted` | Relabelled CSV folder |
| `OUTPUT_DIR`    | `results_regression` | Where results CSV is saved |
| `NORMALIZATION` | `log_standard` | Feature normalization method (see below) |

**Normalization options:**

| Method         | Description |
|----------------|-------------|
| `log_standard` | log1p then StandardScaler — best for skewed VOC data |
| `tic`          | Row-wise Total Ion Current normalisation |
| `minmax`       | Scale each feature to [0, 1] |
| `max`          | Divide each feature by its column max |
| `none`         | No normalization |

**Or run directly:**

```bash
python run_regression.py --data-dir metadata_regression_hibac_us_sorted
python run_regression.py --data-dir metadata_regression_hibac_us_sorted --normalization minmax
python run_regression.py --help
```

---

## Output

| Script                    | Output |
|---------------------------|--------|
| `run_extract_data.sh`     | Relabelled CSVs in `metadata_regression_hibac_us_<input>` |
| `run_extract_sample_a.sh` | Relabelled CSVs in `sample_b_<input>` |
| `run_pipeline.sh`         | `results/results_<timestamp>.csv` |
| `run_regression.sh`       | `results_regression/results_regression_<timestamp>.csv` |

---

## Project Structure

```
.
├── pipeline.py                  # Classification pipeline
├── run_regression.py            # Regression pipeline
├── extact_data.py               # Relabel CSVs by HbA1c
├── extract_data_sample_A.py     # Relabel CSVs by PPBS
│
├── run_pipeline.sh              # Run script for pipeline.py
├── run_regression.sh            # Run script for run_regression.py
├── run_extract_data.sh          # Run script for extact_data.py
├── run_extract_sample_a.sh      # Run script for extract_data_sample_A.py
│
├── utils/
│   ├── create_labels.py         # Random Forest training + sensitivity/specificity
│   ├── split.py                 # Patient-level train/test split utilities
│   └── sort.py                  # Feature sorting helpers
│
└── Voc_list/                    # Clinical Excel data files
```
