
from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "text_pipeline.joblib"

# Load the trained model
model = joblib.load(MODEL_PATH)


def predict_text(message: str):
    if not message or not message.strip():
        raise ValueError("Message cannot be empty")

    prediction = model.predict([message])[0]
    probabilities = model.predict_proba([message])[0]

    # Find the probability associated with the spam class (1)
    spam_index = list(model.classes_).index(1)
    spam_score = float(probabilities[spam_index]) * 100

    verdict = "Spam" if prediction == 1 else "Ham"

    return {
        "verdict": verdict,
        "spam_score": round(spam_score, 2)
    }


if __name__ == "__main__":
    test_message = "Congratulations! You have won a free prize. Claim now!"
    print(predict_text(test_message))
