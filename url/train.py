
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from url.feature_extraction import (
    extract_features,
    FEATURE_NAMES,
    get_hostname
)


# 1. File locations
DATASET_PATH = Path("url/dataset/PhiUSIIL_Phishing_URL_Dataset.csv")
MODEL_PATH = Path("url/model/url_random_forest.joblib")


# 2. Load dataset
print("Loading dataset...")

df = pd.read_csv(DATASET_PATH)

# Use only URL and label
df = df[["URL", "label"]].dropna()

# Verify labels before mapping
actual_labels = set(df["label"].unique())

if actual_labels != {0, 1}:
    raise ValueError(
        f"Unexpected dataset labels: {actual_labels}"
    )

print("Total records:", len(df))
print("Original label counts:")
print(df["label"].value_counts())


# 3. Convert labels
# Original: 0 = phishing, 1 = legitimate
# Our model: 1 = phishing, 0 = legitimate

df["target"] = df["label"].map({
    0: 1,
    1: 0
})


# 4. Extract hostname groups
print("\nPreparing hostname groups...")

groups = []

for index, url in enumerate(df["URL"]):
    hostname = get_hostname(url)

    # Give malformed URLs separate groups
    if not hostname:
        hostname = f"invalid_url_{index}"

    groups.append(hostname)


# 5. Extract exactly eight features
print("\nExtracting URL features...")

X = pd.DataFrame(
    [extract_features(url) for url in df["URL"]],
    columns=FEATURE_NAMES
)

y = df["target"]

print("Feature extraction completed.")
print("Feature columns:", X.columns.tolist())
print("Feature shape:", X.shape)


# 6. Split data by hostname
# This prevents the same hostname from appearing
# in both training and testing data.

print("\nSplitting training and testing data...")

splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

train_indices, test_indices = next(
    splitter.split(X, y, groups=groups)
)

X_train = X.iloc[train_indices]
X_test = X.iloc[test_indices]

y_train = y.iloc[train_indices]
y_test = y.iloc[test_indices]

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining label counts:")
print(y_train.value_counts())

print("\nTesting label counts:")
print(y_test.value_counts())

if set(y_train.unique()) != {0, 1}:
    raise ValueError("Training split does not contain both classes.")

if set(y_test.unique()) != {0, 1}:
    raise ValueError("Testing split does not contain both classes.")


# 7. Train Random Forest
print("\nTraining Random Forest model...")

model = RandomForestClassifier(
    n_estimators=200,
    min_samples_split=4,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

print("Model training completed!")


# 8. Evaluate the model
print("\nEvaluating model...")

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

precision = precision_score(
    y_test, predictions, pos_label=1, zero_division=0
)

recall = recall_score(
    y_test, predictions, pos_label=1, zero_division=0
)

f1 = f1_score(
    y_test, predictions, pos_label=1, zero_division=0
)

print("\nMODEL RESULTS")
print("Accuracy:", round(accuracy, 4))
print("Phishing Precision:", round(precision, 4))
print("Phishing Recall:", round(recall, 4))
print("Phishing F1-score:", round(f1, 4))

print("\nCLASSIFICATION REPORT:")
print(
    classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["Legitimate", "Phishing"],
        zero_division=0
    )
)

print("\nCONFUSION MATRIX:")
print("Order: Legitimate, Phishing")
print(confusion_matrix(y_test, predictions, labels=[0, 1]))


# 9. Save trained model
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "feature_names": FEATURE_NAMES,
        "positive_class": 1,
        "class_meaning": {
            0: "Legitimate",
            1: "Phishing"
        }
    },
    MODEL_PATH
)

print("\nModel saved successfully!")
print("Saved at:", MODEL_PATH)
