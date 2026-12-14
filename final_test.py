
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(BASE_DIR / "extracted_features.csv")

X = df.drop(columns=["label"])
y = df["label"].str.lower().str.strip()

# Reproduce the original untouched test split
X_dev, X_test, y_dev, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = joblib.load(BASE_DIR / "model" / "phishing_model.pkl")

probabilities = model.predict_proba(X_test)
phishing_index = list(model.classes_).index("phishing")

phishing_probs = probabilities[:, phishing_index]

# Selected using validation data
threshold = 0.45

predictions = [
    "phishing" if p >= threshold else "legitimate"
    for p in phishing_probs
]

print("\n--- FINAL TEST RESULTS ---")
print("Threshold:", threshold)

print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2))
print("Precision:", round(precision_score(y_test, predictions, pos_label="phishing") * 100, 2))
print("Recall:", round(recall_score(y_test, predictions, pos_label="phishing") * 100, 2))
print("F1 Score:", round(f1_score(y_test, predictions, pos_label="phishing") * 100, 2))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("Confusion Matrix:")
print(confusion_matrix(
    y_test,
    predictions,
    labels=["legitimate", "phishing"]
))
