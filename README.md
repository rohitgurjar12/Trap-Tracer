# Trap Tracer — Phishing URL Detection System

Trap Tracer is a machine learning-based web application that analyzes URL characteristics to identify potentially phishing URLs and distinguish them from likely legitimate URLs.

The project uses a **Random Forest Classifier** integrated with a Flask backend and an HTML, CSS, and JavaScript frontend.

## Features

- Phishing URL classification.
- Random Forest machine learning model.
- Seven numerical URL features.
- Prediction probabilities for legitimate and phishing classes.
- Flask REST API integration.
- Frontend URL validation.
- Responsive user interface.
- Model health-check endpoint.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Machine Learning | Scikit-learn |
| Model | Random Forest Classifier |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Data Processing | Pandas, NumPy |
| Model Serialization | Joblib |

## Machine Learning Features

The model uses seven numerical features extracted from a submitted URL:

1. `url_length` — Total number of characters.
2. `dot_count` — Number of dots.
3. `uses_https` — Whether the URL starts with HTTPS.
4. `contains_at` — Whether the URL contains an @ symbol.
5. `hyphen_count` — Number of hyphens.
6. `question_mark_count` — Number of question marks.
7. `digit_count` — Number of numerical digits.

## Model Evaluation

The clean Random Forest model was evaluated using a stratified 64/16/20 training, validation, and testing split.

| Metric | Result |
|---|---:|
| Accuracy | 86.83% |
| Precision | 82.32% |
| Recall | 93.76% |
| F1 Score | 87.67% |
| Selected Threshold | 36% |

The classification threshold was selected using validation data and evaluated on an untouched test partition.

See [MODEL_EVALUATION.md](MODEL_EVALUATION.md) for detailed results, confusion matrices, methodology, and limitations.

## Project Structure

```text
Trap_Tracer/
│
├── app.py
├── clean_evaluation.py
├── evaluate_model.py
├── final_test.py
├── extracted_features.csv
├── balanced_urls.csv
│
├── model/
│   ├── phishing_model.pkl
│   ├── phishing_model_clean.pkl
│   ├── feature_names.txt
│   ├── model_metadata.txt
│   ├── model_comparison.csv
│   ├── requirements.txt
│   └── threshold_clean.txt
│
├── static/
│   ├── script.js
│   └── style.css
│
├── templates/
│   └── index.html
│
└── MODEL_EVALUATION.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Trap_Tracer
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install Flask pandas scikit-learn==1.6.1 numpy==2.4.6 scipy==1.16.3 joblib==1.6.0
```

### 5. Run the application

```bash
python app.py
```

### 6. Open the application

Visit:

```text
http://127.0.0.1:5000/
```

## API Endpoints

### GET `/`

Loads the Trap Tracer web interface.

### GET `/health`

Checks whether the machine learning model is loaded and returns model information.

### POST `/predict`

Accepts a URL and returns its classification and model probabilities.

Example request:

```json
{
  "url": "https://example.com"
}
```

Example response:

```json
{
  "prediction": "legitimate",
  "result": "Safe",
  "message": "This URL appears legitimate.",
  "class_probabilities": {
    "legitimate": 85.15,
    "phishing": 14.85
  }
}
```

*The numerical probabilities above are illustrative.*

## Important Limitations

- Predictions are based only on seven numerical URL characteristics.
- The application does not currently inspect webpage content.
- It does not perform live domain reputation checks.
- HTTPS does not guarantee that a website is trustworthy.
- A legitimate prediction does not guarantee website safety.

The model's probabilities are estimates, not guarantees.

## Future Improvements

- Domain reputation and threat-intelligence integration.
- Website content and HTML analysis.
- DNS and domain-age analysis.
- Explainable AI for prediction interpretation.
- Improved model evaluation and generalization.
- Cloud deployment.

## Project Status

**Current stage:** Machine learning integration and Flask backend testing completed.

**Disclaimer:** Trap Tracer is an educational machine learning project and should not be treated as a complete cybersecurity solution.

---

**Trap Tracer — Analyze Before You Trust.**