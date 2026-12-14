
import joblib

# Load the exact feature order
with open("model/feature_names.txt", "r") as file:
    feature_names = [
        line.strip()
        for line in file
        if line.strip()
    ]

print("Features:", feature_names)
print("Number of features:", len(feature_names))

# Load trained Random Forest model
print("\nLoading ML model...")

model = joblib.load("model/phishing_model.pkl")

print("\nModel loaded successfully!")
print("Model type:", type(model).__name__)
print("Expected input features:", model.n_features_in_)

# Verify feature count
assert len(feature_names) == 7
assert model.n_features_in_ == 7

# Verify feature names if available
if hasattr(model, "feature_names_in_"):
    print("Model feature order:", list(model.feature_names_in_))
    assert list(model.feature_names_in_) == feature_names
else:
    print("Model does not expose feature_names_in_.")
    print("Feature count verified; order must be confirmed from training code.")

print("\nAll available checks passed!")
