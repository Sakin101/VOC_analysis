import pandas as pd
import re
def extract_label(filename):  # adjust column name
    if "prediabetic" in filename:
        return "prediabetic"
    elif "t2dm" in filename:
        return "t2dm"
    elif "healthy" in filename:
        return "healthy"
    else:
        return None

def process_filename(filename):
    #breakpoint()
    match = re.search(r'([AB])_(pt\d+)', filename, flags=re.IGNORECASE)
    if match:
        sample_type = match.group(1)
        patient_id = match.group(2)
        return sample_type,patient_id
    else:
        return None,None
def extract_patient_id(filename):
    sample_type,patient_id=process_filename(filename)
    return patient_id
def extract_group(filename):
    sample_type,patient_id=process_filename(filename)    
    return sample_type
def prepare_datset(csv_file):
    df=pd.read_csv(csv_file)
    df=df[1:]
    if "sample" in df.columns:
        sample_col = "sample"
    else:
        sample_col = df.columns[0]
    df["patient_id"] = df[sample_col].apply(extract_patient_id)
    df["group"] = df[sample_col].apply(extract_group)
    df["label"] = df[sample_col].apply(extract_label)
    df = df.dropna(subset=["label"])
    return df
    #breakpoint()
if __name__=="__main__":
    df=prepare_datset("sorted\\Nepal_MAr26_area.xlsx_sorted_sample.csv")

