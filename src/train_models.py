
import joblib
import time
from pathlib import Path
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
DATA_PATH = MODEL_DIR / "processed_data.pkl"

print("\n===== MODEL TRAINING STARTED =====\n")

# Load processed dataset
data = joblib.load(DATA_PATH)

X_train = data["X_train"]
y_train = data["y_train"]

print("Processed dataset loaded successfully.")
print("Training samples:", X_train.shape[0])
print("Total features:", X_train.shape[1])

# Initialize Machine Learning models
models = {
    "naive_bayes": MultinomialNB(alpha=0.5),

    "logistic_regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ),

    "linear_svm": LinearSVC(
        class_weight="balanced",
        random_state=42,
        max_iter=5000
    )
}

# Train and save each model
for model_name, model in models.items():

    print(f"\nTraining {model_name}...")

    start_time = time.time()

    model.fit(X_train, y_train)

    training_time = time.time() - start_time

    model_path = MODEL_DIR / f"{model_name}.pkl"

    joblib.dump(model, model_path)

    print("Training completed successfully.")
    print(f"Training time: {training_time:.2f} seconds")
    print(f"Model saved: {model_path.name}")

print("\n===== ALL MODELS TRAINED SUCCESSFULLY =====")

print("\nTotal models trained:", len(models))
print("Models saved in:", MODEL_DIR)

print("\n===== MODEL TRAINING COMPLETED =====")
