import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request, send_from_directory

from features import add_features, RAW, SOURCE

BASE = Path(__file__).parent
app = Flask(__name__, static_folder=str(BASE / "static"), static_url_path="/static")

with open(BASE / "model.pkl", "rb") as f:
    saved = pickle.load(f)

LIMITS = {
    "age": (18, 100),
    "height": (120, 220),
    "weight": (30, 250),
    "waist": (40, 200),
    "hba1c": (3.0, 15.0),
}


BMI_RANGE = (10, 80)


def predict(age, is_female, height_cm, weight_kg, waist_cm, hba1c):
    bmi = weight_kg / (height_cm / 100) ** 2
    row = pd.DataFrame([[age, is_female, bmi, waist_cm, hba1c]], columns=RAW)
    row = add_features(row)[saved["features"]]
    scaled = saved["scaler"].transform(row)
    prob = float(saved["model"].predict_proba(scaled)[0][1])

    totals = {}
    for name, c in zip(saved["features"], saved["model"].coef_[0] * scaled[0]):
        key = SOURCE.get(name, name)
        totals[key] = totals.get(key, 0) + float(c)
    return prob, float(bmi), totals


@app.get("/")
def home():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/predict")
def predict_route():
    data = request.get_json(silent=True) or {}
    try:
        values = {k: float(data[k]) for k in LIMITS}
        sex = data["sex"]
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Please fill in all fields with numbers."), 400

    for key, (low, high) in LIMITS.items():
        if not low <= values[key] <= high:
            return jsonify(error=f"{key} must be between {low} and {high}."), 400
    if sex not in ("Female", "Male"):
        return jsonify(error="Sex must be Female or Male."), 400
    bmi = values["weight"] / (values["height"] / 100) ** 2
    if not BMI_RANGE[0] <= bmi <= BMI_RANGE[1]:
        return jsonify(error="Height and weight do not look consistent. Please check them."), 400

    prob, bmi, contributions = predict(
        values["age"], 1 if sex == "Female" else 0,
        values["height"], values["weight"], values["waist"], values["hba1c"])
    return jsonify(probability=prob, bmi=bmi, contributions=contributions)


if __name__ == "__main__":
    app.run(debug=True)
