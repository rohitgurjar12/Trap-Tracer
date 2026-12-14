
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

BASE_DIR = Path(__file__).resolve().parent

# Load dataset
df = pd.read_csv(BASE_DIR / "extracted_features.csv")

X = df.drop(columns=["label"])
y = df["label"].str.lower().str.strip()

# First split: 80% development, 20% final test
X_dev, X_test, y_dev, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Second split: training and validation
X_train, X_val, y_train, y_val = train_test_split(
    X_dev, y_dev,
    test_size=0.2,
    random_state=42,
    stratify=y_dev
)

# Load existing model
model = joblib.load(BASE_DIR / "model" / "phishing_model.pkl")

# Evaluate thresholds on validation data only
probabilities = model.predict_proba(X_val)

phishing_index = list(model.classes_).index("phishing")
phishing_probs = probabilities[:, phishing_index]

print("\n--- VALIDATION THRESHOLD ANALYSIS ---")

for threshold in [0.50, 0.45, 0.40, 0.35, 0.30]:

    predictions = [
        "phishing" if p >= threshold else "legitimate"
        for p in phishing_probs
    ]

    print(f"\nThreshold: {threshold}")
    print("Accuracy:", round(accuracy_score(y_val, predictions) * 100, 2))
    print("Precision:", round(precision_score(y_val, predictions, pos_label="phishing") * 100, 2))
    print("Recall:", round(recall_score(y_val, predictions, pos_label="phishing") * 100, 2))
    print("F1 Score:", round(f1_score(y_val, predictions, pos_label="phishing") * 100, 2))
