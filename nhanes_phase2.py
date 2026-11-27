
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_DIR = "nhanes_data"
HOMA_CUTOFF = 2.5

FILES = {
    "DEMO_I": ["SEQN", "RIDAGEYR", "RIAGENDR"],
    "BMX_I": ["SEQN", "BMXBMI", "BMXWAIST"],
    "GHB_I": ["SEQN", "LBXGH"],
    "GLU_I": ["SEQN", "LBXGLU"],
    "INS_I": ["SEQN", "LBXIN"],
}

def read_table(name, cols):
    xpt = os.path.join(DATA_DIR, name + ".xpt")
    xpt_upper = os.path.join(DATA_DIR, name + ".XPT")
    csv = os.path.join(DATA_DIR, name + ".csv")
    if os.path.exists(xpt):
        df = pd.read_sas(xpt, format="xport")
    elif os.path.exists(xpt_upper):
        df = pd.read_sas(xpt_upper, format="xport")
    elif os.path.exists(csv):
        df = pd.read_csv(csv)
    else:
        raise FileNotFoundError(f"Missing {name}.xpt inside the '{DATA_DIR}' folder")
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(f"{name}: column(s) {missing} not found. Columns in file: {list(df.columns)}")
    return df[cols]

tables = [read_table(n, c) for n, c in FILES.items()]
df = tables[0]
for t in tables[1:]:
    df = df.merge(t, on="SEQN", how="inner")

df = df.rename(columns={
    "RIDAGEYR": "Age", "RIAGENDR": "Gender", "BMXBMI": "BMI",
    "BMXWAIST": "Waist", "LBXGH": "HbA1c", "LBXGLU": "Glucose", "LBXIN": "Insulin",
})
print("Merged shape:", df.shape)
print(df.head())

print("\nMissing values per column:")
print(df.isna().sum())
print("\nDuplicate ids:", df["SEQN"].duplicated().sum())
print(df.describe().T)

before = len(df)
df = df[df["Age"] >= 18]
df = df.dropna(subset=["BMI", "Waist", "HbA1c", "Glucose", "Insulin"])
df = df[(df["Glucose"] > 0) & (df["Insulin"] > 0)]
print(f"\nRows kept after cleaning: {len(df)} of {before}")

df["Female"] = (df["Gender"] == 2).astype(int)

df["HOMA_IR"] = df["Glucose"] * df["Insulin"] / 405
df["IR"] = (df["HOMA_IR"] >= HOMA_CUTOFF).astype(int)
target = "IR"

counts = df[target].value_counts().sort_index()
print("\nTarget distribution (0 = not resistant, 1 = resistant):")
print(pd.DataFrame({"count": counts, "percent": (counts / len(df) * 100).round(1)}))

fig, ax = plt.subplots(figsize=(4, 3))
ax.bar(["0 (not resistant)", "1 (resistant)"], counts.values, color=["#4C78A8", "#E45756"])
ax.set_title("Insulin resistance distribution")
ax.set_ylabel("Count")
plt.tight_layout()
plt.show()

features = ["Age", "Female", "BMI", "Waist", "HbA1c"]
X = df[features]
y = df[target]

df[features + ["HOMA_IR"]].hist(figsize=(12, 6), bins=20, color="#4C78A8", edgecolor="white")
plt.suptitle("Distribution of features and HOMA-IR", y=1.02)
plt.tight_layout()
plt.show()

corr = df[features + [target]].corr()
print("\nCorrelation with the target:")
print(corr[target].drop(target).sort_values(ascending=False).round(3))

fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr.columns)))
ax.set_xticklabels(corr.columns, rotation=45, ha="right")
ax.set_yticks(range(len(corr.columns)))
ax.set_yticklabels(corr.columns)
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
fig.colorbar(im)
ax.set_title("Correlation heatmap")
plt.tight_layout()
plt.show()

num_features = ["Age", "BMI", "Waist", "HbA1c"]
fig, axes = plt.subplots(1, len(num_features), figsize=(14, 3.5))
for ax, col in zip(axes, num_features):
    data = [df.loc[df[target] == k, col] for k in (0, 1)]
    ax.boxplot(data)
    ax.set_xticklabels(["0", "1"])
    ax.set_title(col)
    ax.set_xlabel("IR (insulin resistance)")
plt.tight_layout()
plt.show()

cleaned = df[features + [target]]
cleaned.to_csv("cleaned_nhanes.csv", index=False)
print("\nSaved cleaned_nhanes.csv:", cleaned.shape)
print("Missing values left:", int(cleaned.isna().sum().sum()))
