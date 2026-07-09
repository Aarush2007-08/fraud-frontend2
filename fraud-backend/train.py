import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, confusion_matrix
import shap
import pickle
import os

def build_training_matrix(df):
    feature_cols = [
        'amount_zscore_vendor', 'amount_zscore_category', 'days_since_last_invoice',
        'vendor_invoice_count', 'vendor_age_days', 'is_round_number',
        'is_weekend_submission', 'hour_of_day', 'line_item_count', 'has_po_match'
    ]
    
    X = df[feature_cols]
    y = df['is_fraud']
    return X, y, feature_cols

def evaluate_model(y_true, y_pred, label="Test"):
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    cm = confusion_matrix(y_true, y_pred)
    print(f"--- {label} Evaluation ---")
    print(f"Precision: {precision:.3f}")
    print(f"Recall:    {recall:.3f}")
    print(f"Confusion Matrix:\n{cm}")
    return precision, recall

if __name__ == "__main__":
    print("Loading features...")
    df = pd.read_csv('data/features.csv')
    
    X, y, feature_cols = build_training_matrix(df)
    
    print("Splitting data...")
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    
    print("Training XGBoost Model...")
    # Calculate scale_pos_weight for class imbalance
    scale_pos_weight = (y_tr == 0).sum() / (y_tr == 1).sum()
    
    model = XGBClassifier(
        n_estimators=300,
        max_depth=5,
        learning_rate=0.08,
        scale_pos_weight=scale_pos_weight,
        random_state=42
    )
    
    model.fit(X_tr, y_tr)
    
    print("Evaluating Model...")
    preds = model.predict(X_te)
    evaluate_model(y_te, preds)
    
    print("Generating SHAP explainer...")
    explainer = shap.TreeExplainer(model)
    
    print("Saving artifacts...")
    os.makedirs('model', exist_ok=True)
    with open("model/model.pkl", "wb") as f:
        pickle.dump(model, f)
    with open("model/explainer.pkl", "wb") as f:
        pickle.dump(explainer, f)
    with open("model/feature_cols.pkl", "wb") as f:
        pickle.dump(feature_cols, f)
        
    print("Training complete!")
