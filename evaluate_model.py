
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    f1_score
)

BASE_DIR = Path(__file__).resolve().parent

# Load extracted dataset
df = pd.read_csv(BASE_DIR / "extracted_features.csv")

# Separate features and labels
X = df.drop(columns=["label"])
y = df["label"].str.lower().str.strip()

# Reproduce Member 2's train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Load saved Random Forest
model = joblib.load(
    BASE_DIR / "model" / "phishing_model.pkl"
)

# Predict on unseen test data
y_pred = model.predict(X_test)

print("\n--- MODEL EVALUATION ---")

print("Test samples:", len(X_test))

print("\nAccuracy:", round(accuracy_score(y_test, y_pred) * 100, 2), "%")

print("F1 Score:", round(f1_score(
    y_test, y_pred, pos_label="phishing"
) * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_test,
    y_pred,
    labels=["legitimate", "phishing"]
))
