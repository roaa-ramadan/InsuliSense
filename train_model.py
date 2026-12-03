import pickle
import pandas as pd
import matplotlib.pyplot as plt
from features import add_features, FEATURES, RAW
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, ConfusionMatrixDisplay)


df = pd.read_csv("cleaned_nhanes.csv")
df = add_features(df)
features = FEATURES
target = "IR"

X = df[features]
y = df[target]


X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
print("Train rows:", len(X_train), "| Test rows:", len(X_test))


scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)


baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train_s, y_train)


model = LogisticRegression(max_iter=1000)
model.fit(X_train_s, y_train)


raw_scaler = StandardScaler()
raw_model = LogisticRegression(max_iter=1000)
raw_model.fit(raw_scaler.fit_transform(X_train[RAW]), y_train)
X_test_raw_s = raw_scaler.transform(X_test[RAW])


def evaluate(name, m, X_eval):
    pred = m.predict(X_eval)
    auc = roc_auc_score(y_test, m.predict_proba(X_eval)[:, 1])
    print(f"{name:32s} Accuracy={accuracy_score(y_test, pred):.2f}  "
          f"Precision={precision_score(y_test, pred, zero_division=0):.2f}  "
          f"Recall={recall_score(y_test, pred):.2f}  "
          f"F1={f1_score(y_test, pred):.2f}  AUC={auc:.2f}")

print()
evaluate("Baseline (Dummy)", baseline, X_test_s)
evaluate("LogReg - 5 original features", raw_model, X_test_raw_s)
evaluate("LogReg - with engineered features", model, X_test_s)


print("\nCoefficients (bigger = stronger push toward IR):")
for name, c in sorted(zip(features, model.coef_[0]), key=lambda t: -abs(t[1])):
    print(f"  {name:10s} {c:+.2f}")


ConfusionMatrixDisplay.from_estimator(
    model, X_test_s, y_test,
    display_labels=["Not resistant", "Resistant"], cmap="Blues")
plt.title("Confusion Matrix - Logistic Regression (engineered features)")
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=150)
plt.show()


with open("model.pkl", "wb") as f:
    pickle.dump({"model": model, "scaler": scaler, "features": features}, f)
print("\nSaved model.pkl and confusion_matrix.png")
