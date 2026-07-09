import pandas as pd
import numpy as np
from datetime import datetime

def extract_features(invoices_df, vendors_df):
    """
    Extracts features without data leakage. For each invoice, only data prior to its
    invoice_date is used for aggregations.
    """
    # Merge vendor info
    df = invoices_df.merge(vendors_df[['vendor_id', 'category', 'creation_date']], on='vendor_id', how='left')
    
    features = []
    
    # We need to iterate chronologically to ensure no leakage
    # invoices_df is already sorted by date in generate_data.py
    
    vendor_history = {}
    category_history = {}
    
    for idx, row in df.iterrows():
        vid = row['vendor_id']
        cat = row['category']
        amt = row['amount']
        dt = row['invoice_date']
        
        # Initialize history
        if vid not in vendor_history:
            vendor_history[vid] = []
        if pd.isna(cat):
            cat = 'UNKNOWN'
        if cat not in category_history:
            category_history[cat] = []
            
        v_hist = vendor_history[vid]
        c_hist = category_history[cat]
        
        # 1. amount_zscore_vendor
        if len(v_hist) > 1:
            mean_v = np.mean([x['amount'] for x in v_hist])
            std_v = np.std([x['amount'] for x in v_hist])
            std_v = std_v if std_v > 0 else 1.0
            zscore_v = (amt - mean_v) / std_v
        else:
            zscore_v = 0.0
            
        # 2. amount_zscore_category
        if len(c_hist) > 1:
            mean_c = np.mean([x['amount'] for x in c_hist])
            std_c = np.std([x['amount'] for x in c_hist])
            std_c = std_c if std_c > 0 else 1.0
            zscore_c = (amt - mean_c) / std_c
        else:
            zscore_c = 0.0
            
        # 3. days_since_last_invoice
        if len(v_hist) > 0:
            last_dt = v_hist[-1]['date']
            days_since = (dt - last_dt).days
        else:
            days_since = 999 # Some large number for first invoice
            
        # 4. vendor_invoice_count
        v_count = len(v_hist)
        
        # 5. vendor_age_days
        if pd.isna(row['creation_date']):
            v_age = 0 # Ghost vendor
        else:
            v_age = (dt - row['creation_date']).days
            
        # 6. is_round_number
        is_round = 1 if amt % 1000 == 0 or amt % 500 == 0 or amt % 100 == 0 else 0
        
        # 7. is_weekend_submission
        is_weekend = 1 if dt.weekday() >= 5 else 0
        
        # 8. hour_of_day
        hour = dt.hour
        
        # 9. line_item_count (mocking it based on amount if not present, or assume simple logic)
        # We didn't generate this so let's mock it somewhat realistically
        line_item_count = 1 if is_round else np.random.randint(1, 10)
        
        # 10. has_po_match
        has_po = row['has_po']
        
        features.append({
            'invoice_id': row['invoice_id'],
            'amount_zscore_vendor': zscore_v,
            'amount_zscore_category': zscore_c,
            'days_since_last_invoice': days_since,
            'vendor_invoice_count': v_count,
            'vendor_age_days': max(0, v_age),
            'is_round_number': is_round,
            'is_weekend_submission': is_weekend,
            'hour_of_day': hour,
            'line_item_count': line_item_count,
            'has_po_match': has_po
        })
        
        # Update history (only AFTER processing current invoice)
        v_hist.append({'amount': amt, 'date': dt})
        c_hist.append({'amount': amt, 'date': dt})
        
    features_df = pd.DataFrame(features)
    # Merge labels for training
    features_df = features_df.merge(df[['invoice_id', 'is_fraud', 'fraud_type', 'amount', 'vendor_id', 'invoice_date']], on='invoice_id')
    return features_df

if __name__ == "__main__":
    print("Loading data...")
    inv_df = pd.read_csv('data/invoices.csv', parse_dates=['invoice_date'])
    ven_df = pd.read_csv('data/vendors.csv', parse_dates=['creation_date'])
    
    print("Extracting features...")
    feat_df = extract_features(inv_df, ven_df)
    
    feat_df.to_csv('data/features.csv', index=False)
    print("Features extracted and saved to data/features.csv")
