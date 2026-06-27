import os
import re
import json
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_sample_weight
import joblib

def clean_text(text):
    """Basic cleaning: lowercase, remove punctuation, HTML tags, and redundant whitespace."""
    if not isinstance(text, str):
        return ""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    # Lowercase
    text = text.lower()
    # Remove punctuation & special characters (keep alphanumeric and spaces)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def train():
    os.makedirs("models", exist_ok=True)
    
    real_csv_path = "data/real_bug_reports.csv"
    if not os.path.exists(real_csv_path):
        raise FileNotFoundError(f"Real bug reports dataset not found at {real_csv_path}")
        
    print("Loading real-world dataset...")
    df = pd.read_csv(real_csv_path)
    
    # Check shape and columns
    print(f"Loaded {len(df)} records.")
    
    # Map column names: 'Short Description' is the summary/title
    # In this dataset, we don't have a separate long description, so we use 'Short Description' as our text field
    df["bug_title"] = df["Short Description"]
    
    # Drop rows with null text
    df = df.dropna(subset=["bug_title"])
    
    # Map severity labels
    # blocker, critical -> Critical
    # major -> High
    # normal -> Medium
    # minor, trivial -> Low
    severity_map = {
        "blocker": "Critical",
        "critical": "Critical",
        "major": "High",
        "normal": "Medium",
        "minor": "Low",
        "trivial": "Low"
    }
    
    df["severity"] = df["Severity Label"].map(severity_map)
    
    # Drop rows that didn't map correctly
    df = df.dropna(subset=["severity"])
    print(f"Dataset size after cleaning and mapping: {len(df)}")
    
    # Preprocess text
    print("Cleaning bug reports text...")
    df["cleaned_text"] = df["bug_title"].apply(clean_text)
    
    # Drop rows where cleaned text is empty
    df = df[df["cleaned_text"] != ""]
    print(f"Dataset size after dropping empty texts: {len(df)}")
    
    # Calculate baseline (majority class frequency)
    class_counts = df["severity"].value_counts()
    majority_class = class_counts.index[0]
    majority_count = class_counts.iloc[0]
    baseline_accuracy = majority_count / len(df)
    print(f"Majority class baseline: {baseline_accuracy:.4f} ({majority_class})")
    
    # Feature extraction (TF-IDF Vectorizer with unigrams + bigrams)
    print("Vectorizing text using TF-IDF with unigrams and bigrams...")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words='english', max_features=5000)
    X = vectorizer.fit_transform(df["cleaned_text"])
    y = df["severity"]
    
    # Train/Test Split (80/20 stratified)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    
    # Train Multinomial Naive Bayes model with balanced sample weights
    print("Training Multinomial Naive Bayes model with balanced sample weights...")
    sample_weight = compute_sample_weight('balanced', y_train)
    model = MultinomialNB()
    model.fit(X_train, y_train, sample_weight=sample_weight)
    
    # Evaluation
    train_acc = model.score(X_train, y_train)
    test_acc = model.score(X_test, y_test)
    print(f"Train Accuracy: {train_acc:.4f}")
    print(f"Test Accuracy: {test_acc:.4f}")
    
    # Predictions and metrics
    y_pred = model.predict(X_test)
    
    # Classification Report
    report = classification_report(y_test, y_pred, output_dict=True)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred, labels=["Critical", "High", "Medium", "Low"])
    print("Confusion Matrix:")
    print(cm)
    
    # Save Model artifacts
    model_path = "models/severity_classifier.joblib"
    vec_path = "models/tfidf_vectorizer.joblib"
    metrics_path = "models/metrics.json"
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vec_path)
    print(f"Model saved to {model_path}")
    print(f"Vectorizer saved to {vec_path}")
    
    # Format and save metrics to JSON
    # Convert numpy types to native python types for JSON serialization
    metrics_data = {
        "dataset_size": len(df),
        "majority_class_baseline": float(baseline_accuracy),
        "majority_class_name": majority_class,
        "test_accuracy": float(test_acc),
        "train_accuracy": float(train_acc),
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
        "class_labels": ["Critical", "High", "Medium", "Low"]
    }
    
    with open(metrics_path, "w") as f:
        json.dump(metrics_data, f, indent=4)
    print(f"Metrics saved to {metrics_path}")

if __name__ == "__main__":
    train()
