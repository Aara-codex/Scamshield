
import joblib
import pandas as pd

from pathlib import Path
from urllib.parse import urlsplit
from url.feature_extraction import extract_features, FEATURE_NAMES


# 1. Load the saved model
MODEL_PATH = (
    Path(__file__).resolve().parent
    / "model"
    / "url_random_forest.joblib"
)

saved_data = joblib.load(MODEL_PATH)
model = saved_data["model"]


# 2. Validate the input URL
def validate_url(url):

    if not isinstance(url, str):
        raise ValueError("URL must be a string.")

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    if any(char.isspace() for char in url):
        raise ValueError("URL must not contain spaces.")

    try:
        parsed = urlsplit(url)

        if parsed.scheme.lower() not in ("http", "https"):
            raise ValueError("URL must start with http:// or https://")

        if not parsed.hostname:
            raise ValueError("Invalid URL: hostname is missing.")

        # Validate the port if one is provided
        _ = parsed.port

    except ValueError as error:
        raise ValueError(f"Invalid URL: {error}")

    return url


# 3. Generate reasons from URL features
def generate_reasons(features, verdict):

    reasons = []

    if features["has_https"] == 0:
        reasons.append("URL does not use HTTPS")

    if features["has_ip"] == 1:
        reasons.append("URL uses an IP address as its hostname")

    if features["has_at"] == 1:
        reasons.append("URL contains an @ symbol")

    if features["suspicious_words"] > 0:
        reasons.append(
            f"URL contains {features['suspicious_words']} suspicious keyword(s)"
        )

    if features["subdomain_count"] > 1:
        reasons.append("URL contains multiple subdomains")

    if features["url_length"] > 75:
        reasons.append("URL is unusually long")

    if features["hyphen_count"] > 3:
        reasons.append("URL contains several hyphens")

    if not reasons:
        if verdict == "Phishing":
            reasons.append(
                "The model classified this URL as phishing based on its combined features"
            )
        else:
            reasons.append(
                "No suspicious patterns detected by the selected URL features"
            )

    return reasons


# 4. Main prediction function
def predict_url(url):

    # Validate input
    url = validate_url(url)

    # Extract eight URL features
    features = extract_features(url)

    # Arrange features in the same order as training
    input_data = pd.DataFrame(
        [[features[name] for name in FEATURE_NAMES]],
        columns=FEATURE_NAMES
    )

    # Predict URL class
    prediction = model.predict(input_data)[0]

    # Calculate phishing probability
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

    # Generate prediction reasons
    reasons = generate_reasons(features, verdict)

    # Return consistent result
    return {
        "input_type": "url",
        "url": url,
        "verdict": verdict,
        "risk_level": risk_level,
        "risk_score": risk_score,
        "reasons": reasons
    }


# 5. Test prediction when running this file directly
if __name__ == "__main__":

    test_url = input("\nEnter a URL to check: ")

    try:
        result = predict_url(test_url)

        print("\nSCAMSHIELD URL SCAN RESULT")
        print("--------------------------")

        for key, value in result.items():
            print(f"{key}: {value}")

    except ValueError as error:
        print(f"\nInput Error: {error}")
