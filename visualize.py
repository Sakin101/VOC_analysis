import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("results_20260428_105955.csv")
df['file_short'] = df['file'].apply(lambda x: x.split('.')[0])
metrics = ['accuracy', 'macro_f1', 'weighted_f1']
tasks = df['task'].unique()
for task in tasks:
    df_task = df[df['task'] == task]
    df_melt = df_task.melt(
        id_vars=['file_short', 'sample_type'],
        value_vars=metrics,
        var_name='metric',
        value_name='value'
    )

    # Create plot
    plt.figure(figsize=(12, 6))
    
    sns.barplot(
        data=df_melt,
        x='file_short',
        y='value',
        hue='metric'
    )

    plt.title(f"Metrics Comparison for Task: {task}")
    plt.xlabel("File")
    plt.ylabel("Metric Value")
    plt.xticks(rotation=45, ha='right')
    plt.legend(title="Metric")

    plt.tight_layout()
    plt.show()