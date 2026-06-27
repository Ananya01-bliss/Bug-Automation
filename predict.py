import os
import re
import joblib

# Cache models inside the module to avoid reloading on every request
_model = None
_vectorizer = None

def _load_model_and_vectorizer():
    global _model, _vectorizer
    if _model is None or _vectorizer is None:
        # Load relative to this file's directory
        base_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(base_dir, "models", "severity_classifier.joblib")
        vectorizer_path = os.path.join(base_dir, "models", "tfidf_vectorizer.joblib")
        
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            raise FileNotFoundError(
                f"Model or Vectorizer files not found at {model_path} / {vectorizer_path}. "
                f"Please run train_classifier.py first."
            )
            
        _model = joblib.load(model_path)
        _vectorizer = joblib.load(vectorizer_path)
    return _model, _vectorizer

def clean_text(text):
    """Basic text cleaning corresponding to the training phase."""
    if not isinstance(text, str):
        return ""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    # Lowercase
    text = text.lower()
    # Remove punctuation
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def predict_severity(title, description, debug=False):
    """Predicts severity from title and description.
    
    Returns:
        (predicted_label, probability_dict)
    """
    model, vectorizer = _load_model_and_vectorizer()
    
    # Combine title and description (matching training strategy)
    combined_text = f"{title} {description}"
    cleaned = clean_text(combined_text)
    
    if not cleaned:
        # Default fallback if input text is completely empty
        return "Medium", {label: 0.25 for label in ["Critical", "High", "Medium", "Low"]}
        
    if debug:
        print(f"[DEBUG] Prediction input text: {cleaned}")

    # Transform text using the trained vectorizer
    features = vectorizer.transform([cleaned])
    
    # Predict label
    predicted_label = str(model.predict(features)[0])
    
    # Predict probabilities for each class
    probabilities = model.predict_proba(features)[0]
    classes = model.classes_
    
    # Map classes to their corresponding probabilities
    prob_dict = {str(classes[i]): float(probabilities[i]) for i in range(len(classes))}
    
    # Ensure all 4 classes are present in the output, defaulting to 0.0 if not found
    for label in ["Critical", "High", "Medium", "Low"]:
        if label not in prob_dict:
            prob_dict[label] = 0.0
            
    return predicted_label, prob_dict

def severity_to_priority(severity):
    """Suggests default priority based on severity level."""
    mapping = {
        "Critical": "P0",
        "High": "P1",
        "Medium": "P2",
        "Low": "P3"
    }
    return mapping.get(severity, "P2")

# Simple verification block
if __name__ == "__main__":
    test_title = "OOM crash on checkout page load"
    test_desc = "When loading checkout, memory usage climbs to 100% and the server crashes with a heap space error."
    label, probs = predict_severity(test_title, test_desc)
    print("Test prediction:")
    print(f"Title: {test_title}")
    print(f"Predicted Severity: {label}")
    print(f"Confidence Probs: {probs}")
    print(f"Suggested Priority: {severity_to_priority(label)}")
