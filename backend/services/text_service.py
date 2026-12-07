
from text.predict import predict_text


def check_text(message: str):
    result = predict_text(message)

    spam_score = result["spam_score"]
    verdict = result["verdict"]

    if spam_score >= 70:
        risk_level = "High"
    elif spam_score >= 40:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "input_type": "text",
        "verdict": verdict,
        "risk_level": risk_level,
        "risk_score": spam_score,
        "reasons": [
            f"The text model classified this message as {verdict.lower()}."
        ]
    }
