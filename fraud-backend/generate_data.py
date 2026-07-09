import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_vendors(num_vendors=100):
    np.random.seed(42)
    categories = ['IT Services', 'Office Supplies', 'Marketing', 'Consulting', 'Logistics']
    
    vendors = []
    for i in range(num_vendors):
        vendor_id = f"V_{i:04d}"
        category = np.random.choice(categories)
        typical_amount = np.random.uniform(8000, 120000)
        volatility = np.random.uniform(0.05, 0.3)
        creation_date = datetime(2023, 1, 1) + timedelta(days=np.random.randint(0, 365))
        
        vendors.append({
            'vendor_id': vendor_id,
            'name': f"Vendor_{i}",
            'category': category,
            'tax_id': f"TAX_{np.random.randint(10000, 99999)}",
            'creation_date': creation_date,
            'typical_amount': typical_amount,
            'volatility': volatility
        })
    
    return pd.DataFrame(vendors)

def generate_invoices(vendors_df, num_invoices=2000):
    np.random.seed(42)
    random.seed(42)
    
    invoices = []
    current_date = datetime(2024, 1, 1)
    
    # 80% clean, 6% duplicates, 6% inflated, 5% ghost, 3% cycle anomalies
    clean_count = int(num_invoices * 0.80)
    dup_count = int(num_invoices * 0.06)
    inflated_count = int(num_invoices * 0.06)
    ghost_count = int(num_invoices * 0.05)
    cycle_count = num_invoices - clean_count - dup_count - inflated_count - ghost_count
    
    # Generate Clean
    for _ in range(clean_count):
        v = vendors_df.sample(1).iloc[0]
        amount = np.random.normal(v['typical_amount'], v['typical_amount'] * v['volatility'])
        amount = max(100, round(amount, 2))
        inv_date = current_date + timedelta(days=np.random.randint(0, 365))
        # mostly non-round
        if amount % 100 == 0:
            amount += round(np.random.uniform(0.1, 99.9), 2)
            
        invoices.append({
            'invoice_id': f"INV_{len(invoices):05d}",
            'vendor_id': v['vendor_id'],
            'amount': amount,
            'invoice_date': inv_date,
            'has_po': 1,
            'is_fraud': 0,
            'fraud_type': 'none'
        })
        
    # Generate Duplicates
    base_invoices = random.choices(invoices, k=dup_count)
    for base in base_invoices:
        # Near copy: amount +/- 0.10, within 1-10 days, missing PO
        amount = round(base['amount'] + np.random.uniform(-0.10, 0.10), 2)
        inv_date = base['invoice_date'] + timedelta(days=np.random.randint(1, 10))
        invoices.append({
            'invoice_id': f"INV_{len(invoices):05d}",
            'vendor_id': base['vendor_id'],
            'amount': amount,
            'invoice_date': inv_date,
            'has_po': 0,
            'is_fraud': 1,
            'fraud_type': 'duplicate'
        })
        
    # Generate Inflated
    for _ in range(inflated_count):
        v = vendors_df.sample(1).iloc[0]
        # 2.5x - 5x typical amount, suspiciously round
        multiplier = np.random.uniform(2.5, 5.0)
        amount = round(v['typical_amount'] * multiplier, -3) # round to thousands
        inv_date = current_date + timedelta(days=np.random.randint(0, 365))
        invoices.append({
            'invoice_id': f"INV_{len(invoices):05d}",
            'vendor_id': v['vendor_id'],
            'amount': amount,
            'invoice_date': inv_date,
            'has_po': np.random.choice([0, 1], p=[0.7, 0.3]),
            'is_fraud': 1,
            'fraud_type': 'inflated'
        })
        
    # Generate Ghost
    for _ in range(ghost_count):
        amount = round(np.random.uniform(5000, 50000), 2)
        # Random off-hours time (represented in features later, but we will keep dates simple and handle hour in features if needed)
        # We will add an hour column for simplicity to extract it later
        inv_date = current_date + timedelta(days=np.random.randint(0, 365), hours=np.random.randint(1, 4)) # 1 AM - 4 AM
        invoices.append({
            'invoice_id': f"INV_{len(invoices):05d}",
            'vendor_id': f"GHOST_{np.random.randint(100, 999)}",
            'amount': amount,
            'invoice_date': inv_date,
            'has_po': 0,
            'is_fraud': 1,
            'fraud_type': 'ghost'
        })
        
    # Generate Cycle Anomalies (Burst billing)
    for _ in range(cycle_count):
        v = vendors_df.sample(1).iloc[0]
        base_date = current_date + timedelta(days=np.random.randint(0, 300))
        # Create a burst of invoices in a short window
        amount = np.random.normal(v['typical_amount'], v['typical_amount'] * v['volatility'])
        amount = max(100, round(amount, 2))
        
        invoices.append({
            'invoice_id': f"INV_{len(invoices):05d}",
            'vendor_id': v['vendor_id'],
            'amount': amount,
            'invoice_date': base_date + timedelta(hours=np.random.randint(1, 48)),
            'has_po': 1,
            'is_fraud': 1,
            'fraud_type': 'cycle'
        })

    df_invoices = pd.DataFrame(invoices)
    # Sort by date so history is chronological
    df_invoices = df_invoices.sort_values('invoice_date').reset_index(drop=True)
    return df_invoices

if __name__ == "__main__":
    print("Generating vendors...")
    vendors_df = generate_vendors()
    print("Generating invoices...")
    invoices_df = generate_invoices(vendors_df)
    
    vendors_df.to_csv('data/vendors.csv', index=False)
    invoices_df.to_csv('data/invoices.csv', index=False)
    print("Data generation complete. Saved to data/vendors.csv and data/invoices.csv")
