#!/usr/bin/env python
"""Verification script for Automated Bug Classification System"""

import os
import sys
import json
import pandas as pd
import joblib

def check_datasets():
    print("\n=== DATASETS ===")
    
    # Check synthetic data
    if os.path.exists("data/bugs.csv"):
        df_bugs = pd.read_csv("data/bugs.csv")
        print(f"✓ data/bugs.csv exists ({len(df_bugs)} records)")
    else:
        print("✗ data/bugs.csv NOT FOUND")
        
    # Check real data
    if os.path.exists("data/real_bug_reports.csv"):
        df_real = pd.read_csv("data/real_bug_reports.csv")
        print(f"✓ data/real_bug_reports.csv exists ({len(df_real)} records)")
        print(f"  Columns: {df_real.columns.tolist()[:5]}...")
        if "Severity Label" in df_real.columns:
            print(f"  Severity values: {df_real['Severity Label'].unique()}")
    else:
        print("✗ data/real_bug_reports.csv NOT FOUND")

def check_models():
    print("\n=== MODELS ===")
    
    # Check classifier
    if os.path.exists("models/severity_classifier.joblib"):
        model = joblib.load("models/severity_classifier.joblib")
        print(f"✓ models/severity_classifier.joblib loaded")
        print(f"  Classes: {model.classes_.tolist()}")
    else:
        print("✗ models/severity_classifier.joblib NOT FOUND")
        
    # Check vectorizer
    if os.path.exists("models/tfidf_vectorizer.joblib"):
        vec = joblib.load("models/tfidf_vectorizer.joblib")
        print(f"✓ models/tfidf_vectorizer.joblib loaded")
        print(f"  Features: {vec.n_features_in_}")
    else:
        print("✗ models/tfidf_vectorizer.joblib NOT FOUND")
        
    # Check metrics
    if os.path.exists("models/metrics.json"):
        with open("models/metrics.json") as f:
            metrics = json.load(f)
        print(f"✓ models/metrics.json loaded")
        print(f"  Test Accuracy: {metrics.get('test_accuracy', 'N/A'):.2%}")
        print(f"  Baseline: {metrics.get('majority_class_baseline', 'N/A'):.2%}")
    else:
        print("✗ models/metrics.json NOT FOUND")

def check_modules():
    print("\n=== PYTHON MODULES ===")
    
    modules = ["streamlit", "pandas", "plotly", "sklearn", "joblib", "numpy", "faker"]
    for mod in modules:
        try:
            __import__(mod)
            print(f"✓ {mod}")
        except ImportError:
            print(f"✗ {mod} NOT INSTALLED")

def test_predict():
    print("\n=== PREDICTION TEST ===")
    
    try:
        from predict import predict_severity, severity_to_priority
        
        test_title = "Application crashes with NullPointerException"
        test_desc = "When clicking on the payment button, the app crashes with a null pointer exception"
        
        sev, conf = predict_severity(test_title, test_desc)
        priority = severity_to_priority(sev)
        
        print(f"✓ Prediction successful")
        print(f"  Title: {test_title[:40]}...")
        print(f"  Predicted Severity: {sev}")
        print(f"  Priority: {priority}")
        print(f"  Confidence: {conf[sev]:.2%}")
    except Exception as e:
        print(f"✗ Prediction failed: {e}")

if __name__ == "__main__":
    print("=" * 50)
    print("Automated Bug Classification System — Verification")
    print("=" * 50)
    
    check_datasets()
    check_models()
    check_modules()
    test_predict()
    
    print("\n" + "=" * 50)
    print("Verification complete!")
    print("=" * 50)
