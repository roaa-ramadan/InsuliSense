import pandas as pd

RAW = ["Age", "Female", "BMI", "Waist", "HbA1c"]
FEATURES = RAW + ["Waist_BMI", "BMI_sq", "Age_sq", "HbA1c_high"]


SOURCE = {"Waist_BMI": "Waist", "BMI_sq": "BMI", "Age_sq": "Age", "HbA1c_high": "HbA1c"}


def add_features(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["Waist_BMI"] = d["Waist"] / d["BMI"]
    d["BMI_sq"] = d["BMI"] ** 2
    d["Age_sq"] = d["Age"] ** 2
    d["HbA1c_high"] = (d["HbA1c"] >= 5.7).astype(int)
    return d
