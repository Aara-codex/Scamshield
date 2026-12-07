
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# 1. Locate the dataset
BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "SMSSpamCollection"
MODEL_DIR = BASE_DIR / "model"

# 2. Load the dataset
data = pd.read_csv(
    DATASET_PATH,
    sep="\t",
    names=["label", "message"],
    encoding="utf-8"
)

# 3. Convert labels into numbers
data["label"] = data["label"].map({
    "ham": 0,
    "spam": 1
})

data = data.dropna()

X = data["message"]
y = data["label"]

print("Total messages:", len(data))
print("Label distribution:")
print(data["label"].value_counts())

# 4. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 5. Build the ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=2
    )),
    ("classifier", LogisticRegression(max_iter=1000))
])

# 6. Train the model
print("\nTraining ScamShield text model...")
model.fit(X_train, y_train)

# 7. Evaluate the model
predictions = model.predict(X_test)

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["Ham", "Spam"]
))

print("Confusion Matrix:")
print(confusion_matrix(y_test, predictions))

# 8. Save the trained model
MODEL_DIR.mkdir(parents=True, exist_ok=True)

model_path = MODEL_DIR / "text_pipeline.joblib"
joblib.dump(model, model_path)

print("\nModel saved successfully!")
print("Location:", model_path)
