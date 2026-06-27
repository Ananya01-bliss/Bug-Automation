import os
import joblib
import numpy as np

base_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(base_dir, 'models', 'severity_classifier.joblib')
vec_path = os.path.join(base_dir, 'models', 'tfidf_vectorizer.joblib')

model = joblib.load(model_path)
vectorizer = joblib.load(vec_path)

feature_names = vectorizer.get_feature_names_out()
classes = model.classes_

for severity in classes:
    class_index = np.where(classes == severity)[0][0]
    log_probs = model.feature_log_prob_[class_index]
    top_indices = np.argsort(log_probs)[::-1][:15]
    top_terms = [(feature_names[i], float(log_probs[i])) for i in top_indices]
    print(f"\n[{severity}] Top 15 highest-weighted terms")
    for term, weight in top_terms:
        print(f"{term}: {weight:.4f}")
