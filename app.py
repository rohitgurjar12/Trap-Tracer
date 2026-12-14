
from flask import Flask, jsonify, render_template
import joblib
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Initialize Flask
app = Flask(__name__)

# Load feature names
FEATURE_PATH = BASE_DIR / "model" / "feature_names.txt"

with open(FEATURE_PATH, "r") as file:
    feature_names = [
        line.strip()
        for line in file
        if line.strip()
    ]

# Load trained ML model
MODEL_PATH = BASE_DIR / "model" / "phishing_model_clean.pkl"
THRESHOLD_PATH = BASE_DIR / "model" / "threshold_clean.txt"

print("Loading Trap Tracer ML model...")

model = joblib.load(MODEL_PATH)
PHISHING_THRESHOLD = float(
    THRESHOLD_PATH.read_text(encoding="utf-8").strip()
)

print("Model loaded successfully!")
print("Model type:", type(model).__name__)
print("Features:", feature_names)
print("Phishing threshold:", PHISHING_THRESHOLD)


def extract_features(url):
    url = url.strip()

    features = {
        "url_length": len(url),
        "dot_count": url.count("."),
        "uses_https": int(url.lower().startswith("https://")),
        "contains_at": int("@" in url),
        "hyphen_count": url.count("-"),
        "question_mark_count": url.count("?"),
        "digit_count": sum(char.isdigit() for char in url)
    }

    # Maintain the exact feature order used during training
    return [features[name] for name in feature_names]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "success",
        "model_loaded": True,
        "model_type": type(model).__name__,
        "expected_features": model.n_features_in_,
        "feature_names": feature_names,
        "model_classes": model.classes_.tolist()
    })



@app.route("/predict", methods=["POST"])
def predict():
    from flask import request

    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("url"), str):
        return jsonify({"error": "Please provide a valid URL."}), 400

    url = data["url"].strip()

    if not url:
        return jsonify({
            "error": "Please provide a valid URL."
        }), 400

    if not url.startswith(("http://", "https://")):
        return jsonify({
            "error": "URL must start with http:// or https://"
        }), 400

    try:
        features = extract_features(url)
        probabilities = model.predict_proba([features])[0]

        class_probabilities = {
            str(label): round(float(probability) * 100, 2)
            for label, probability in zip(model.classes_, probabilities)
        }

        phishing_probability = class_probabilities["phishing"]

        prediction = (
            "phishing"
            if phishing_probability >= PHISHING_THRESHOLD * 100
            else "legitimate"
        )

        return jsonify({
            "url": url,
            "prediction": str(prediction),
            "result": (
                "Safe"
                if prediction == "legitimate"
                else "Phishing"
            ),
            "message": (
                "This URL appears legitimate."
                if prediction == "legitimate"
                else "Warning! This URL may be a phishing website."
            ),
            "class_probabilities": class_probabilities,
            "features": features
    })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
