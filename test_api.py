import requests
import time
import subprocess
import os
import signal
import sys

def test_api():
    url = "http://127.0.0.1:8000/invoices/check"
    
    # Wait for server to start
    for _ in range(10):
        try:
            requests.get("http://127.0.0.1:8000/")
            break
        except:
            time.sleep(1)

    # 1. Clean Invoice
    print("\n--- Testing Clean Invoice ---")
    req1 = {
        "vendor_id": "V_0001",
        "amount": 25000.50,
        "invoice_date": "2024-05-15T10:00:00",
        "po_number": "PO-12345"
    }
    res1 = requests.post(url, json=req1).json()
    print(res1['verdict'], res1['evidence']['rule_reason'])
    
    # 2. Duplicate Invoice
    print("\n--- Testing Duplicate Invoice ---")
    req2 = {
        "vendor_id": "V_0001",
        "amount": 25000.50,
        "invoice_date": "2024-05-18T10:00:00",
        "po_number": "PO-12345"
    }
    res2 = requests.post(url, json=req2).json()
    print(res2['verdict'], res2['evidence']['rule_reason'])
    
    # 3. Ghost Vendor
    print("\n--- Testing Ghost Vendor ---")
    req3 = {
        "vendor_id": "GHOST_XYZ",
        "amount": 15000.00,
        "invoice_date": "2024-06-01T02:00:00"
    }
    res3 = requests.post(url, json=req3).json()
    print(res3['verdict'], res3['evidence']['rule_reason'])

if __name__ == "__main__":
    # Start server
    proc = subprocess.Popen(["uvicorn", "app:app", "--port", "8000"], cwd="d:/RobochipX/fraud-backend")
    
    try:
        test_api()
    finally:
        proc.terminate()
        proc.wait()
