# 🩺 InsuliSense

**Estimate your risk of insulin resistance from simple measurements.**
The only lab value needed is HbA1c, a routine blood test.

> 🔗 **Live demo: https://insulisense-g2jbstcuxuem94xgniyqqd.streamlit.app/

<p align="center">
  <img src="screenshots/form.png" width="45%" alt="Input form">
  <img src="screenshots/result.png" width="45%" alt="Result card">
</p>

---

## The problem

Insulin resistance often goes unnoticed for years and can lead to type 2 diabetes.
The standard way to measure it (HOMA-IR) needs fasting glucose **and** insulin blood tests,
which most people never do. InsuliSense gives an early, easy estimate using measurements
anyone can take at home (age, sex, height, weight, waist) plus one common lab value (HbA1c).

**Who is it for?** Adults who want to know if they should talk to a doctor about a proper test.

## How it works

1. The user enters age, sex, height, weight, waist and HbA1c.
2. BMI is calculated automatically.
3. A Logistic Regression model returns the probability of insulin resistance.
4. The app shows a risk level (low / moderate / high), the factors that affected the result,
   and simple advice.

## Data

- **Source:** [NHANES 2015-2016](https://wwwn.cdc.gov/nchs/nhanes/) (US CDC), public data.
- **Files used:** DEMO_I, BMX_I, GHB_I, GLU_I, INS_I, merged on `SEQN`.
- **Size after cleaning:** 2,399 adults (age ≥ 18), no missing values.
- **Label:** HOMA-IR = Glucose × Insulin / 405. `IR = 1` if HOMA-IR ≥ 2.5.
- **Original features:** Age, Female (0/1), BMI, Waist, HbA1c.
- **Engineered features (calculated from the original ones):** Waist/BMI ratio, BMI squared, Age squared,
  and a flag `HbA1c_high` (1 if HbA1c ≥ 5.7, the usual prediabetes cut-off).

**No data leakage:** Glucose and Insulin are used only to build the label.
They are **not** model inputs. The train/test split is done first, and the scaler is fitted on the
training set only.
<p align="center">
  <img src="screenshots/heatmap.png" width="45%" alt="Correlation heatmap">
  <img src="screenshots/distributions.png" width="45%" alt="Feature distributions">
</p>

## Model and results

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Baseline (always predicts the most common class) | ~0.50 | 0.00 | 0.00 | 0.00 |
| **Logistic Regression** | **0.76** | **0.78** | **0.71** | **0.75** |

Evaluated on a held-out test set (20%, 480 people, stratified, `random_state=42`).

<p align="center"><img src="confusion_matrix.png" width="50%" alt="Confusion matrix"></p>

BMI and waist circumference are the strongest predictors, followed by HbA1c.

## Run it locally

```bash
git clone https://github.com/roaa-ramadan/InsuliSense.git
cd InsuliSense
pip install -r requirements.txt
streamlit run app.py
```

To retrain the model, download the five NHANES `.XPT` files into a `nhanes_data/` folder, then:

```bash
python nhanes_phase2.py   # exploration, cleaning, plots -> cleaned_nhanes.csv
python train_model.py     # training and evaluation       -> model.pkl
```

## Project structure

```
InsuliSense/
├── app.py                # Streamlit app
├── features.py           # engineered features (shared by training and the app)
├── nhanes_phase2.py      # data exploration and cleaning
├── train_model.py        # training, evaluation, saving the model
├── cleaned_nhanes.csv    # cleaned dataset
├── model.pkl             # trained model + scaler
├── confusion_matrix.png
└── requirements.txt
```

## Limitations

- The HOMA-IR cut-off (2.5) is a common convention, but it varies between studies and populations.
- The model misses about **29%** of insulin-resistant people (recall 0.71), so a low result is not a guarantee.
- Trained on US adults only; it may not generalize to other populations.
- The inputs are self-measured (waist, weight), so errors in measurement affect the result.
- **This tool is for awareness only. It is not a medical diagnosis.**

## Market readiness

**Value.** Existing screening questionnaires estimate the risk of *diabetes*. InsuliSense targets the
earlier step, *insulin resistance*, which can be present years before blood sugar rises. It needs only
measurements people can take at home plus one routine lab value (HbA1c), and it explains the result in
plain language with simple next steps.

**How it compares.**

| Tool | What it estimates | Inputs | Lab test needed? |
|---|---|---|---|
| [CDC Prediabetes Risk Test](https://www.cdc.gov/prediabetes/risktest/about-the-test.html) | Prediabetes risk (score) | Questionnaire (age, height, weight, ...) | No |
| [FINDRISC](https://www.mdcalc.com/calc/4000/findrisc-finnish-diabetes-risk-score) | Type 2 diabetes risk | Age, sex, BMI, blood pressure medication, past high glucose, activity, diet, family history | No |
| [HOMA2 Calculator](https://www2.dtu.ox.ac.uk/homacalculator/) (Oxford) | Insulin sensitivity and beta-cell function | Fasting glucose and fasting insulin | **Yes, two tests** |
| **InsuliSense** | **Insulin resistance risk** | Age, sex, height, weight, waist, HbA1c | **One routine test (HbA1c)** |

InsuliSense sits between the two groups: more specific than diabetes questionnaires, and far easier to
use than the HOMA calculators. It is a student prototype and has **not** been clinically validated, unlike
the tools above.

**Sustainability ideas.**
- Retrain with newer NHANES cycles and other populations (for example, Middle East and North Africa data).
- Add a version without HbA1c, and an Arabic interface, to reach more users.
- Let users re-check over time and see how waist or weight changes affect their risk.
- Partner with clinics or pharmacies as a free pre-screening step before blood tests.
- Validate the model with real clinical data before any real-world use.

## Future work

- **Smartwatch and sensors:** connect the app to a smartwatch or a wearable sensor (for example a continuous glucose monitor)
  so that measurements such as glucose level, heart rate, activity and sleep are read automatically instead of typed by hand.
- **Track over time:** save the readings and show how the risk changes week by week, with alerts when it rises.
- **Better accuracy:** the new sensor data (glucose, blood pressure) gives the model information the current five inputs do not have.
- **Wider data:** retrain with more NHANES cycles and with data from other countries.
- **Arabic interface** and a version for users without lab results.

## Author

Roaa Ramadan, Machine Learning course project.
