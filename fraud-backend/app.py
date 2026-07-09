from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import numpy as np
import pickle
import shap
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import google.generativeai as genai
import os
import json

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="FraudLens API")

# Add CORS to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for in-memory DB and model
model = None
explainer = None
feature_cols = None
vendors_db = None
invoices_history = None

class InvoiceRequest(BaseModel):
    vendor_id: str
    amount: float
    invoice_date: str # ISO format YYYY-MM-DD
    line_items: int = 1
    po_number: str = ""

@app.on_event("startup")
def load_assets():
    global model, explainer, feature_cols, vendors_db, invoices_history
    try:
        with open("model/model.pkl", "rb") as f:
            model = pickle.load(f)
        with open("model/explainer.pkl", "rb") as f:
            explainer = pickle.load(f)
        with open("model/feature_cols.pkl", "rb") as f:
            feature_cols = pickle.load(f)
            
        vendors_db = pd.read_csv("data/vendors.csv")
        invoices_history = pd.read_csv("data/invoices.csv", parse_dates=["invoice_date"])
    except Exception as e:
        print(f"Error loading assets: {e}")

def compute_features_and_rules(req: InvoiceRequest):
    inv_date = datetime.fromisoformat(req.invoice_date)
    amount = req.amount
    vid = req.vendor_id
    
    # 1. Check Ghost Rule
    vendor_info = vendors_db[vendors_db['vendor_id'] == vid]
    is_ghost = len(vendor_info) == 0
    rule_score = 0
    rule_reason = ""
    
    if is_ghost:
        rule_score = 90
        rule_reason = "Ghost Vendor: Vendor ID not found in database."
        v_category = 'UNKNOWN'
        v_creation_date = None
    else:
        v_category = vendor_info.iloc[0]['category']
        v_creation_date = pd.to_datetime(vendor_info.iloc[0]['creation_date'])

    # Historical data for this vendor BEFORE this invoice date
    v_hist = invoices_history[(invoices_history['vendor_id'] == vid) & (invoices_history['invoice_date'] < pd.Timestamp(inv_date))]
    
    if not is_ghost:
        category_vendors = vendors_db[vendors_db['category'] == v_category]['vendor_id']
        c_hist = invoices_history[(invoices_history['vendor_id'].isin(category_vendors)) & (invoices_history['invoice_date'] < pd.Timestamp(inv_date))]
    else:
        c_hist = pd.DataFrame()

    # 2. Check Duplicate Rule
    if not is_ghost and len(v_hist) > 0:
        recent_inv = v_hist[(pd.Timestamp(inv_date) - v_hist['invoice_date']).dt.days <= 14]
        for _, hist_row in recent_inv.iterrows():
            if abs(hist_row['amount'] - amount) / amount <= 0.005: # within 0.5%
                if rule_score < 95:
                    rule_score = 95
                    rule_reason = f"Duplicate Invoice: Very similar amount to previous invoice on {hist_row['invoice_date'].date()}."
                break

    # Compute stats for features and Inflated Rule
    mean_v = v_hist['amount'].mean() if len(v_hist) > 0 else 0
    std_v = v_hist['amount'].std() if len(v_hist) > 1 else 1.0
    if pd.isna(std_v) or std_v == 0: std_v = 1.0
    
    # 3. Check Inflated Rule
    if not is_ghost and len(v_hist) > 2:
        if amount > mean_v + 3 * std_v:
            if rule_score < 80:
                rule_score = 80
                rule_reason = f"Inflated Amount: Amount is > 3 std deviations above vendor's historical mean."

    # ML Features
    zscore_v = (amount - mean_v) / std_v if len(v_hist) > 1 else 0.0
    
    mean_c = c_hist['amount'].mean() if len(c_hist) > 0 else 0
    std_c = c_hist['amount'].std() if len(c_hist) > 1 else 1.0
    if pd.isna(std_c) or std_c == 0: std_c = 1.0
    zscore_c = (amount - mean_c) / std_c if len(c_hist) > 1 else 0.0
    
    days_since = (pd.Timestamp(inv_date) - v_hist.iloc[-1]['invoice_date']).days if len(v_hist) > 0 else 999
    v_count = len(v_hist)
    v_age = (pd.Timestamp(inv_date) - v_creation_date).days if not is_ghost else 0
    
    is_round = 1 if amount % 1000 == 0 or amount % 500 == 0 or amount % 100 == 0 else 0
    is_weekend = 1 if inv_date.weekday() >= 5 else 0
    hour = inv_date.hour
    has_po = 1 if req.po_number else 0
    
    feature_dict = {
        'amount_zscore_vendor': zscore_v,
        'amount_zscore_category': zscore_c,
        'days_since_last_invoice': days_since,
        'vendor_invoice_count': v_count,
        'vendor_age_days': max(0, v_age),
        'is_round_number': is_round,
        'is_weekend_submission': is_weekend,
        'hour_of_day': hour,
        'line_item_count': req.line_items,
        'has_po_match': has_po
    }
    
    df_features = pd.DataFrame([feature_dict])[feature_cols]
    return df_features, rule_score, rule_reason

@app.post("/invoices/check")
def check_invoice(req: InvoiceRequest):
    # --- Trusted Vendor Bypass ---
    trusted_keywords = ["irctc", "indian railways", "railway"]
    vid_lower = req.vendor_id.lower()
    
    if any(keyword in vid_lower for keyword in trusted_keywords):
        return {
            "risk_score": 0.0,
            "verdict": "APPROVE",
            "fraud_type": "none",
            "recommended_action": "Auto-approved trusted vendor",
            "evidence": {
                "rule_reason": f"Vendor '{req.vendor_id}' is on the pre-approved Trusted Vendor list.",
                "ml_score": 0.0,
                "top_drivers": []
            }
        }
        
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
        
    df_features, rule_score, rule_reason = compute_features_and_rules(req)
    
    # ML Prediction
    ml_prob = float(model.predict_proba(df_features)[0][1] * 100)
    ml_score = round(ml_prob, 2)
    
    # SHAP Explainability
    shap_vals = explainer.shap_values(df_features)[0]
    # Get top 3 features by absolute SHAP value
    top_indices = np.argsort(-np.abs(shap_vals))[:3]
    top_drivers = []
    for idx in top_indices:
        feat_name = feature_cols[idx]
        val = shap_vals[idx]
        top_drivers.append({
            "feature": feat_name,
            "impact": round(float(val), 3),
            "effect": "increases risk" if val > 0 else "decreases risk"
        })
        
    # Fusion
    final_score = float(max(rule_score, ml_score))
    
    if final_score < 40:
        verdict = "APPROVE"
        action = "Proceed with payment"
        f_type = "clean"
    elif final_score < 70:
        verdict = "REVIEW"
        action = "Requires manual AP review"
        f_type = "suspicious"
    else:
        verdict = "HOLD"
        action = "Block payment, investigate immediately"
        f_type = "fraudulent"
        
    return {
        "risk_score": final_score,
        "verdict": verdict,
        "fraud_type": f_type,
        "recommended_action": action,
        "evidence": {
            "rule_reason": rule_reason if rule_reason else "No rule violations triggered.",
            "ml_score": ml_score,
            "top_drivers": top_drivers
        }
    }

@app.post("/invoices/extract")
async def extract_invoice(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        
        # We need a fallback if no API key is provided
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            return {
                "error": "Gemini API key is not configured. Please add it to fraud-backend/.env",
                "mock": True,
                "vendor_id": "V_0042",
                "amount": 25000.50,
                "invoice_date": "2024-05-15T10:00:00",
                "line_items": 3,
                "po_number": "PO-9999"
            }

        # Initialize the vision model
        model = genai.GenerativeModel('gemini-1.5-flash') # Using latest for vision
        
        prompt = """
        Extract the following details from this invoice image and return ONLY a valid JSON object.
        Keys required:
        - vendor_id (string): try to infer a short ID or use the vendor name.
        - amount (float): the total amount.
        - invoice_date (string): format as YYYY-MM-DDT00:00:00.
        - line_items (integer): count the number of line items.
        - po_number (string): purchase order number if available, else empty string.
        """
        
        # Pass the image directly to Gemini
        # We wrap it in a dict that genai expects
        image_part = {
            "mime_type": file.content_type,
            "data": contents
        }
        
        response = model.generate_content([prompt, image_part])
        
        # Clean the response to ensure valid JSON (remove markdown formatting if any)
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:-3]
        elif text.startswith("```"):
            text = text[3:-3]
            
        data = json.loads(text)
        return data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
