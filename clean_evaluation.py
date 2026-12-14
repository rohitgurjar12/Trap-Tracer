
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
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

# Load dataset
df = pd.read_csv(BASE_DIR / "extracted_features.csv")

X = df.drop(columns=["label"])
y = df["label"].str.lower().str.strip()

# 1. Split into development (80%) and untouched test (20%)
X_dev, X_test, y_dev, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 2. Split development into training (64%) and validation (16%)
X_train, X_val, y_train, y_val = train_test_split(
    X_dev, y_dev,
    test_size=0.20,
    random_state=42,
    stratify=y_dev
)

print("Dataset split:")
print("Training:", len(X_train))
print("Validation:", len(X_val))
print("Testing:", len(X_test))

# 3. Train a fresh Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

print("\nTraining new Random Forest model...")
model.fit(X_train, y_train)
print("Training completed.")

# 4. Select threshold using validation data only
probabilities = model.predict_proba(X_val)
phishing_index = list(model.classes_).index("phishing")
val_phishing_probs = probabilities[:, phishing_index]

best_threshold = 0.50
best_f1 = -1

for threshold in [i / 100 for i in range(30, 71)]:

    predictions = [
        "phishing" if p >= threshold else "legitimate"
        for p in val_phishing_probs
    ]

    score = f1_score(
        y_val,
        predictions,
        pos_label="phishing"
    )

    if score > best_f1:
        best_f1 = score
        best_threshold = threshold

print("\n--- VALIDATION RESULTS ---")
print("Selected threshold:", best_threshold)
print("Validation F1:", round(best_f1 * 100, 2), "%")

# 5. Evaluate exactly once on untouched test data
test_probabilities = model.predict_proba(X_test)
test_phishing_probs = test_probabilities[:, phishing_index]

test_predictions = [
    "phishing" if p >= best_threshold else "legitimate"
    for p in test_phishing_probs
]

print("\n--- FINAL TEST RESULTS ---")
print("Threshold:", best_threshold)

print(
    "Accuracy:",
    round(accuracy_score(y_test, test_predictions) * 100, 2), "%"
)

print(
    "Precision:",
    round(precision_score(
        y_test, test_predictions, pos_label="phishing"
    ) * 100, 2), "%"
)

print(
    "Recall:",
    round(recall_score(
        y_test, test_predictions, pos_label="phishing"
    ) * 100, 2), "%"
)

print(
    "F1 Score:",
    round(f1_score(
        y_test, test_predictions, pos_label="phishing"
    ) * 100, 2), "%"
)

print("\nClassification Report:")
print(classification_report(y_test, test_predictions))

print("Confusion Matrix:")
print(confusion_matrix(
    y_test,
    test_predictions,
    labels=["legitimate", "phishing"]
))

# 6. Save separately; original model remains untouched
model_path = BASE_DIR / "model" / "phishing_model_clean.pkl"
threshold_path = BASE_DIR / "model" / "threshold_clean.txt"

joblib.dump(model, model_path, compress=3)
threshold_path.write_text(str(best_threshold), encoding="utf-8")

print("\nNew model saved:", model_path.name)
print("Threshold saved:", threshold_path.name)
print("Original model was not modified.")
