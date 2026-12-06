
import joblib
import pandas as pd

from pathlib import Path
from feature_extraction import extract_features, FEATURE_NAMES


# 1. Load the saved model
MODEL_PATH = Path("url/model/url_random_forest.joblib")

saved_data = joblib.load(MODEL_PATH)
model = saved_data["model"]

print("ScamShield URL model loaded successfully!")


# 2. Prediction function
def predict_url(url):

    # Extract eight URL features
    features = extract_features(url)

    # Arrange features in the same order as training
    input_data = pd.DataFrame(
        [[features[name] for name in FEATURE_NAMES]],
        columns=FEATURE_NAMES
    )

    # Predict the URL
    prediction = model.predict(input_data)[0]

    # Get phishing probability
    probabilities = model.predict_proba(input_data)[0]
    phishing_index = list(model.classes_).index(1)

    risk_score = round(probabilities[phishing_index] * 100)

    # Determine verdict
    if prediction == 1:
        verdict = "Phishing"
    else:
        verdict = "Legitimate"

    # Determine risk level
    if risk_score >= 70:
        risk_level = "High"
    elif risk_score >= 40:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "input_type": "url",
        "url": url,
        "verdict": verdict,
        "risk_level": risk_level,
        "risk_score": risk_score
    }


# 3. Test the prediction
if __name__ == "__main__":

    test_url = input("\nEnter a URL to check: ")

    result = predict_url(test_url)

    print("\nSCAMSHIELD URL SCAN RESULT")
    print("--------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
