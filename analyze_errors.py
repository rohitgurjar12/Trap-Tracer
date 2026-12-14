import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(BASE_DIR / "extracted_features.csv")

X = df.drop(columns=["label"])
y = df["label"].str.lower().str.strip()

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = joblib.load(BASE_DIR / "model" / "phishing_model.pkl")

predictions = model.predict(X_test)

errors = X_test.copy()
errors["actual"] = y_test.values
errors["predicted"] = predictions

false_negatives = errors[
    (errors["actual"] == "phishing") &
    (errors["predicted"] == "legitimate")
]

print("\n--- PHISHING URLS MISCLASSIFIED AS LEGITIMATE ---")
print("Total false negatives:", len(false_negatives))
print(false_negatives.head(10).to_string(index=False))

true_positives = errors[
    (errors["actual"] == "phishing") &
    (errors["predicted"] == "phishing")
]

print("\n--- COMPARISON ---")

print("\nFalse Negative Feature Averages:")
print(false_negatives.drop(
    columns=["actual", "predicted"]
).mean().round(2))

print("\nTrue Positive Feature Averages:")
print(true_positives.drop(
    columns=["actual", "predicted"]
).mean().round(2))

print("\n--- FALSE NEGATIVE PREDICTION PROBABILITIES ---")

sample = X_test.loc[false_negatives.index].head(10)

probabilities = model.predict_proba(sample)

for i, (_, row) in enumerate(sample.iterrows()):
    print(
        f"Sample {i+1}: "
        f"Legitimate={probabilities[i][0]*100:.2f}% | "
        f"Phishing={probabilities[i][1]*100:.2f}%"
    )