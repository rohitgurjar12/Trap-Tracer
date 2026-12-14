# Trap Tracer — Model Evaluation

## 1. Project overview

Trap Tracer is a phishing URL classification project. It uses a Random Forest classifier to classify a submitted URL as either `legitimate` or `phishing`.

The model uses seven numerical URL features:

1. `url_length`
2. `dot_count`
3. `uses_https`
4. `contains_at`
5. `hyphen_count`
6. `question_mark_count`
7. `digit_count`

The feature order must remain consistent between training and prediction.

## 2. Dataset

The evaluation used `extracted_features.csv`.

| Dataset detail | Value |
|---|---:|
| Total records | 339,723 |
| Legitimate records | 170,000 |
| Phishing records | 169,723 |
| Numerical features | 7 |
| Label column | `label` |
| Missing values | 0 |

The dataset is close to balanced, with similar numbers of legitimate and phishing records.

## 3. Original model

The original model was supplied for integration and was trained using a stratified 80/20 train-test split:

- Training set: 271,778 records
- Test set: 67,945 records
- `random_state=42`
- `RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)`

The original evaluation used the model's default 50% classification threshold.

### Original model results

| Metric | Result |
|---|---:|
| Accuracy | 87.05% |
| Precision (phishing) | 84.33% |
| Recall (phishing) | 91.00% |
| F1 score (phishing) | 87.54% |
| Classification threshold | 50% |

### Original confusion matrix

Rows are actual labels and columns are predicted labels. Label order is `legitimate`, then `phishing`.

| Actual \ Predicted | Legitimate | Phishing |
|---|---:|---:|
| Legitimate | 28,258 | 5,742 |
| Phishing | 3,055 | 30,890 |

## 4. Clean model evaluation

A separate model was trained to evaluate threshold selection with a validation set that was not used to fit that model.

The data was split using stratification and `random_state=42`:

| Split | Percentage | Records |
|---|---:|---:|
| Training | 64% | 217,422 |
| Validation | 16% | 54,356 |
| Test | 20% | 67,945 |
| Total | 100% | 339,723 |

The clean model used:

```python
RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)
```

The model was fitted on the training partition. Candidate phishing thresholds from 0.30 through 0.70, in increments of 0.01, were evaluated on the validation partition. The threshold with the highest validation F1 score was selected.

### Selected threshold

| Validation detail | Result |
|---|---:|
| Selected threshold | 0.36 (36%) |
| Validation F1 score | 87.65% |

The selected threshold was then applied to the untouched test partition.

### Clean model final test results

| Metric | Result |
|---|---:|
| Accuracy | 86.83% |
| Precision (phishing) | 82.32% |
| Recall (phishing) | 93.76% |
| F1 score (phishing) | 87.67% |
| Classification threshold | 36% |

### Clean model confusion matrix

Rows are actual labels and columns are predicted labels. Label order is `legitimate`, then `phishing`.

| Actual \ Predicted | Legitimate | Phishing |
|---|---:|---:|
| Legitimate | 27,166 | 6,834 |
| Phishing | 2,117 | 31,828 |

## 5. Comparison

| Metric | Original model (50%) | Clean model (36%) |
|---|---:|---:|
| Accuracy | 87.05% | 86.83% |
| Precision (phishing) | 84.33% | 82.32% |
| Recall (phishing) | 91.00% | 93.76% |
| F1 score (phishing) | 87.54% | 87.67% |

### Interpretation

At its selected 36% threshold, the clean model detected more phishing examples in the test set: 31,828 compared with 30,890 for the original model. It also missed fewer phishing examples: 2,117 compared with 3,055.

The clean model also flagged more legitimate examples as phishing: 6,834 compared with 5,742. Its phishing precision and overall accuracy were lower, while its phishing recall and F1 score were slightly higher.

This reflects a trade-off: lowering the phishing threshold makes the classifier more likely to flag a URL as phishing. That can increase phishing recall while also increasing false positives.

**Comparison caveat:** This is not a perfectly controlled, like-for-like model comparison. The original model was trained on 80% of the data, while the clean model was trained on 64%. The original model used a 50% threshold; the clean model's 36% threshold was selected using a separate validation partition. The results should be presented with these differences disclosed.

The original model's earlier 45% threshold experiment on the test set was exploratory and should not be described as an independently validated threshold-selection procedure.

## 6. Flask integration

The clean model is saved separately from the original model:

- `model/phishing_model_clean.pkl`
- `model/threshold_clean.txt`

The Flask application loads the clean model and reads its threshold from `threshold_clean.txt`. The stored threshold is `0.36`; the prediction code converts it to a percentage when comparing it with the phishing probability expressed from 0 to 100.

The original `model/phishing_model.pkl` was preserved and not overwritten.

The following integration checks were completed:

- Flask health endpoint reported a loaded `RandomForestClassifier`.
- The model reported seven expected features and the expected class labels.
- A test of `https://www.google.com` returned **Likely legitimate**, with a 96.66% legitimate model estimate.
- A dataset-labelled phishing URL returned **Potential phishing detected**, with a 99.75% phishing model estimate.
- Frontend empty-input and invalid-URL checks returned the expected validation messages.
- Backend API tests confirmed a valid request returns prediction data and invalid empty or prefix-less requests are rejected.

These are functional checks, not a substitute for a larger independent real-world security assessment. Dataset labels are not live reputation checks.

## 7. Limitations

Trap Tracer currently bases its prediction on seven numerical URL characteristics only. It does not currently:

- Visit or inspect the destination website.
- Analyze webpage HTML, scripts, forms, or page content.
- Check domain age, DNS records, certificates, or hosting information.
- Query live threat-intelligence feeds or URL reputation services.
- Guarantee that a URL classified as legitimate is safe.

HTTPS is one of the input features, but HTTPS alone does not establish that a website is trustworthy. Phishing websites can also use HTTPS.

The displayed class probabilities are model estimates, not guarantees of safety or calibrated real-world risk.

## 8. Conclusion

The clean evaluation produced an F1 score of **87.67%** and phishing recall of **93.76%** on the untouched test partition at a validation-selected threshold of **36%**. This operating point catches more phishing examples than the original 50% operating point, but it also produces more false positives.

For the current Trap Tracer integration, the clean model is loaded separately and the original model remains preserved. Any claim about model performance should identify the dataset, split procedure, threshold, and limitations described in this document.
