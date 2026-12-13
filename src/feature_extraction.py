
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleaned_dataset.csv"
MODEL_DIR = BASE_DIR / "models"

print("\n===== FEATURE EXTRACTION STARTED =====\n")

# Load cleaned dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully.")
print("Total messages:", len(df))

# Input and target
X = df["message"]
y = df["target"]

# Split dataset: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

# Initialize TF-IDF vectorizer
vectorizer = TfidfVectorizer(
    lowercase=True,
    max_features=10000,
    ngram_range=(1, 2),
    sublinear_tf=True
)

# Fit only on training data
X_train_tfidf = vectorizer.fit_transform(X_train)

# Transform testing data
X_test_tfidf = vectorizer.transform(X_test)

print("\nTF-IDF transformation completed.")

print("Training feature shape:", X_train_tfidf.shape)
print("Testing feature shape:", X_test_tfidf.shape)

print("Total vocabulary size:", len(vectorizer.vocabulary_))

# Create model directory
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Save TF-IDF vectorizer
joblib.dump(
    vectorizer,
    MODEL_DIR / "tfidf_vectorizer.pkl"
)

# Save processed training and testing data
joblib.dump(
    {
        "X_train": X_train_tfidf,
        "X_test": X_test_tfidf,
        "y_train": y_train,
        "y_test": y_test
    },
    MODEL_DIR / "processed_data.pkl"
)

print("\nTF-IDF vectorizer saved successfully.")
print("Processed data saved successfully.")

print("\n===== FEATURE EXTRACTION COMPLETED =====")
