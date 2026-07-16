from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix


def run_experiment(train_patients, test_patients, df,sample_type,subtract=False):
    train_df = df[df["patient_id"].isin(train_patients)]
    test_df = df[df["patient_id"].isin(test_patients)]
    
    if "sample" in train_df.columns:
        sample_col = "sample"
    else:
        sample_col = train_df.columns[0]
    if subtract:
        train_a = train_df[train_df["group"] == "A"].copy()
        train_b = train_df[train_df["group"] == "B"].copy()
        test_a = test_df[test_df["group"] == "A"].copy()
        test_b = test_df[test_df["group"] == "B"].copy()
        meta_cols = [sample_col, "patient_id", "group", "label",
                 "target", "sort_key"]
        feature_cols = [c for c in train_a.columns if c not in meta_cols]
        train_a = train_a.set_index("patient_id")
        train_b = train_b.set_index("patient_id")
        #breakpoint()
        test_a = test_a.set_index("patient_id")
        test_b = test_b.set_index("patient_id")
        common_train = train_a.index.intersection(train_b.index)
        common_test = test_a.index.intersection(test_b.index)
        #breakpoint()
        train_a = train_a.loc[common_train]
        train_b = train_b.loc[common_train]
        test_a = test_a.loc[common_test]
        test_b = test_b.loc[common_test]
        X_train = train_b[feature_cols] - train_a[feature_cols]
        X_test = test_b[feature_cols] - test_a[feature_cols]
        #breakpoint()
        y_train = train_b["target"]
        y_test = test_b["target"]
    
    else:
        train_exp = train_df[train_df["group"] == sample_type].copy()
        test_exp  = test_df[test_df["group"] == sample_type].copy()
        meta_cols = [sample_col, "patient_id", "group", "label","target","sort_key"]
        feature_cols = [c for c in train_exp.columns if c not in meta_cols]
        feature_cols = [c for c in feature_cols if c in test_exp.columns]
        X_train = train_exp[feature_cols]
        y_train = train_exp["target"]
        X_test = test_exp[feature_cols]
        y_test = test_exp["target"]
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)
    
    print(f"\n=== Experiment | Sample: {sample_type} ===")
    report = classification_report(y_pred=y_pred, y_true=y_test, output_dict=True)

    cm = confusion_matrix(y_true=y_test, y_pred=y_pred)
    # Binary classification: cm = [[TN, FP], [FN, TP]]
    tn, fp, fn, tp = cm.ravel() if cm.shape == (2, 2) else (None, None, None, None)
    sensitivity = tp / (tp + fn) if (tp is not None and (tp + fn) > 0) else None
    specificity = tn / (tn + fp) if (tn is not None and (tn + fp) > 0) else None

    result = {
        "accuracy":          report.get("accuracy", None),
        "macro_f1":          report.get("macro avg",    {}).get("f1-score", None),
        "weighted_f1":       report.get("weighted avg", {}).get("f1-score", None),
        "macro_precision":   report.get("macro avg",    {}).get("precision", None),
        "macro_recall":      report.get("macro avg",    {}).get("recall", None),
        "sensitivity":       sensitivity,
        "specificity":       specificity,
        "n_train":           len(X_train),
        "n_test":            len(X_test),
        "n_features":        len(feature_cols),
    }

    # Per-class F1 (e.g. f1_0, f1_1)
    for label_key, metrics in report.items():
        if isinstance(metrics, dict):
            result[f"f1_{label_key}"] = metrics.get("f1-score", None)

    print(f"\n=== Sample: {sample_type} ===")
    #print(classification_report(y_test, y_pred))

    return result

def split_patient(df, test_size=0.2, random_state=42,regression=False):
    if not regression:
        patient_df = df.groupby("patient_id")["target"].agg(lambda x: x.mode()[0]).reset_index()
        patient_df.columns = ["patient_id", "label"]

        train_patients, test_patients = train_test_split(
        patient_df["patient_id"],
        test_size=test_size,
        random_state=random_state,
        stratify=patient_df["label"]
    )
        return train_patients.values, test_patients.values
    else:
        patient_ids = df["patient_id"].unique()
        train_patients, test_patients = train_test_split(
        patient_ids,
        test_size=test_size,
        random_state=random_state
    )
        return train_patients, test_patients
def map_labels(df_exp,class_map):
    df_exp["target"] = df_exp["label"].map(class_map)
    df_exp = df_exp.dropna(subset=["target"])
    df_exp["target"]=df_exp["target"].astype(int)
    return df_exp

if __name__=="__main__":
    
#     CLASS_MAPS = {
#     "pred_vs_t2": {
#         "prediabetic": 0,
#         "t2dm": 1
#     },
#     "pred_vs_others": {
#         "prediabetic": 0,
#         "t2dm": 1,
#         "healthy": 1
#     },
#     "healthy_vs_others": {
#         "healthy": 0,
#         "t2dm": 1,
#         "prediabetic": 1
#     }
# }
#     files=os.listdir("sorted")
#     all_results = []
#     for key in CLASS_MAPS.keys():
#         df=prepare_datset("C:\\Users\\sachi\\Desktop\Code\\Data analysis\\sorted\\Nepal_MAr26_area.xlsx_sorted_sample.csv")
#         df=map_labels(df_exp=df,class_map=
#         CLASS_MAPS[key])
#         train_patient,test_patient=split_patient(df=df)
#         for file in files:
#             df=prepare_datset(os.path.join("sorted",file))
#             df_exp = map_labels(df.copy(), class_map=CLASS_MAPS[key])
#             for j in ["A","B"]:
#                 result=run_experiment(train_patient,test_patient,df=df_exp,sample_type=j)
#                 result["file"]        = file
#                 result["task"]        = key
#                 result["sample_type"] = j
#                 all_results.append(result)
#     results_df = pd.DataFrame(all_results)
#     id_cols  = ["file", "task", "sample_type"]
#     val_cols = [c for c in results_df.columns if c not in id_cols]
#     results_df = results_df[id_cols + val_cols]

#     timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
#     output_path = f"results_{timestamp}.csv"
#     results_df.to_csv(output_path, index=False)

#     print(f"\nResults saved to: {output_path}")
#     print(results_df.to_string(index=False))
    pass