
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

model = joblib.load(
    BASE_DIR / "model" / "phishing_model.pkl"
)

feature_names = [
    "url_length",
    "dot_count",
    "uses_https",
    "contains_at",
    "hyphen_count",
    "question_mark_count",
    "digit_count"
]

importance = model.feature_importances_

results = sorted(
    zip(feature_names, importance),
    key=lambda x: x[1],
    reverse=True
)

print("\n--- RANDOM FOREST FEATURE IMPORTANCE ---")

for name, score in results:
    print(f"{name:25s} {score * 100:.2f}%")
