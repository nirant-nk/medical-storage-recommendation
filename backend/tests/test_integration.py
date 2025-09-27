import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import text

def test_sales_transaction_atomicity(client, auth_headers):
    """Test that sales transaction properly decrements stock atomically"""
    
    # First, create a medicine and stock
    medicine_data = {
        "Name": "Test Medicine",
        "GenericName": "Test Generic",
        "Brand": "Test Brand",
        "Price": 10.50
    }
    
    medicine_response = client.post("/api/medicines", json=medicine_data, headers=auth_headers)
    assert medicine_response.status_code == 200
    assert medicine_response.json() == {"message": "created"}
    
    # Get the created medicine from the list
    response = client.get("/api/medicines", headers=auth_headers)
    assert response.status_code == 200
    medicines = response.json()
    created_medicine = None
    for med in medicines:
        if med["Name"] == medicine_data["Name"]:
            created_medicine = med
            break
    assert created_medicine is not None
    medicine_id = created_medicine["MedicineID"]
    
    supplier_data = {
        "Name": "Test Supplier",
        "ContactPerson": "John Doe",
        "PhoneNumber": "+1234567890",
        "Email": "test@supplier.com"
    }
    
    supplier_response = client.post("/api/suppliers", json=supplier_data, headers=auth_headers)
    assert supplier_response.status_code == 200
    assert supplier_response.json() == {"message": "created"}
    
    # Get the created supplier from the list
    response = client.get("/api/suppliers", headers=auth_headers)
    assert response.status_code == 200
    suppliers = response.json()
    created_supplier = None
    for supplier in suppliers:
        if supplier["Name"] == supplier_data["Name"]:
            created_supplier = supplier
            break
    assert created_supplier is not None
    supplier_id = created_supplier["SupplierID"]
    
    # Add stock
    stock_data = {
        "MedicineID": medicine_id,
        "SupplierID": supplier_id,
        "BatchNumber": "BATCH001",
        "Quantity": 100,  # Note: restock endpoint expects "Quantity", not "QuantityAvailable"
        "ReorderLevel": 10,
        "ExpiryDate": "2025-12-31",
        "UnitCost": 5.00
    }
    
    stock_response = client.post("/api/stock/restock", json=stock_data, headers=auth_headers)
    assert stock_response.status_code == 200
    assert stock_response.json() == {"message": "restocked"}
    
    # Get the created stock from the list
    response = client.get("/api/stock", headers=auth_headers)
    assert response.status_code == 200
    stock_list = response.json()
    created_stock = None
    for stock in stock_list:
        if stock["MedicineID"] == medicine_id and stock["BatchNumber"] == "BATCH001":
            created_stock = stock
            break
    assert created_stock is not None
    stock_id = created_stock["StockID"]
    
    # Get initial stock quantity from the list
    response = client.get("/api/stock", headers=auth_headers)
    assert response.status_code == 200
    stock_list = response.json()
    initial_stock = None
    for stock in stock_list:
        if stock["StockID"] == stock_id:
            initial_stock = stock
            break
    assert initial_stock is not None
    initial_quantity = initial_stock["QuantityAvailable"]
    
    # Create a sale
    sale_data = {
        "items": [{
            "MedicineID": medicine_id,
            "StockID": stock_id,
            "Quantity": 5,
            "UnitPrice": 10.50
        }]
    }
    
    sale_response = client.post("/api/sales", json=sale_data, headers=auth_headers)
    assert sale_response.status_code == 200
    
    # Check that stock was decremented
    response = client.get("/api/stock", headers=auth_headers)
    assert response.status_code == 200
    stock_list = response.json()
    updated_stock = None
    for stock in stock_list:
        if stock["StockID"] == stock_id:
            updated_stock = stock
            break
    assert updated_stock is not None
    updated_quantity = updated_stock["QuantityAvailable"]
    
    assert updated_quantity == initial_quantity - 5

def test_reorder_alert_generation(client, auth_headers):
    """Test that reorder alerts are generated when stock is low"""
    
    # Create medicine and supplier
    medicine_data = {
        "Name": "Low Stock Medicine",
        "GenericName": "Low Stock Generic",
        "Brand": "Test Brand",
        "Price": 10.50
    }
    
    medicine_response = client.post("/api/medicines", json=medicine_data, headers=auth_headers)
    assert medicine_response.status_code == 200
    assert medicine_response.json() == {"message": "created"}
    
    # Get the created medicine from the list
    response = client.get("/api/medicines", headers=auth_headers)
    assert response.status_code == 200
    medicines = response.json()
    created_medicine = None
    for med in medicines:
        if med["Name"] == medicine_data["Name"]:
            created_medicine = med
            break
    assert created_medicine is not None
    medicine_id = created_medicine["MedicineID"]
    
    supplier_data = {
        "Name": "Test Supplier",
        "ContactPerson": "John Doe",
        "PhoneNumber": "+1234567890",
        "Email": "test@supplier.com"
    }
    
    supplier_response = client.post("/api/suppliers", json=supplier_data, headers=auth_headers)
    assert supplier_response.status_code == 200
    assert supplier_response.json() == {"message": "created"}
    
    # Get the created supplier from the list
    response = client.get("/api/suppliers", headers=auth_headers)
    assert response.status_code == 200
    suppliers = response.json()
    created_supplier = None
    for supplier in suppliers:
        if supplier["Name"] == supplier_data["Name"]:
            created_supplier = supplier
            break
    assert created_supplier is not None
    supplier_id = created_supplier["SupplierID"]
    
    # Add stock with low quantity (below reorder level)
    stock_data = {
        "MedicineID": medicine_id,
        "SupplierID": supplier_id,
        "BatchNumber": "LOWBATCH001",
        "Quantity": 5,  # Low quantity
        "ReorderLevel": 10,      # Above available quantity
        "ExpiryDate": "2025-12-31",
        "UnitCost": 5.00
    }
    
    stock_response = client.post("/api/stock/restock", json=stock_data, headers=auth_headers)
    assert stock_response.status_code == 200
    
    # Check reorder alerts
    alerts_response = client.get("/api/alerts/reorder", headers=auth_headers)
    assert alerts_response.status_code == 200
    alerts = alerts_response.json()
    
    # Should have at least one reorder alert
    assert len(alerts) >= 1
    assert any(alert["MedicineID"] == medicine_id for alert in alerts)
