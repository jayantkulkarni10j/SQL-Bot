import os
from sqlalchemy import create_engine, text
from utils.config import SQL_SERVER_CONNECTION_STRING

# Sequential statements to ensure PyODBC executes them correctly without batch errors
SQL_STATEMENTS = [
    "DROP TABLE IF EXISTS PO_Items;",
    "DROP TABLE IF EXISTS Purchase_Orders;",
    "DROP TABLE IF EXISTS Shipments;",
    "DROP TABLE IF EXISTS Order_Items;",
    "DROP TABLE IF EXISTS Orders;",
    "DROP TABLE IF EXISTS Inventory;",
    "DROP TABLE IF EXISTS Customers;",
    "DROP TABLE IF EXISTS Warehouses;",
    "DROP TABLE IF EXISTS Products;",
    "DROP TABLE IF EXISTS Suppliers;",

    """CREATE TABLE Suppliers (
        supplier_id INT PRIMARY KEY,
        supplier_name VARCHAR(100),
        location VARCHAR(100),
        contact_email VARCHAR(100)
    );""",

    """CREATE TABLE Products (
        product_id INT PRIMARY KEY,
        product_name VARCHAR(100),
        category VARCHAR(50),
        unit_price DECIMAL(10,2)
    );""",

    """CREATE TABLE Warehouses (
        warehouse_id INT PRIMARY KEY,
        warehouse_name VARCHAR(100),
        location VARCHAR(100)
    );""",

    """CREATE TABLE Customers (
        customer_id INT PRIMARY KEY,
        customer_name VARCHAR(100),
        location VARCHAR(100)
    );""",

    """CREATE TABLE Inventory (
        inventory_id INT PRIMARY KEY,
        product_id INT,
        warehouse_id INT,
        quantity INT,
        FOREIGN KEY (product_id) REFERENCES Products(product_id),
        FOREIGN KEY (warehouse_id) REFERENCES Warehouses(warehouse_id)
    );""",

    """CREATE TABLE Orders (
        order_id INT PRIMARY KEY,
        customer_id INT,
        order_date DATE,
        status VARCHAR(50),
        FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
    );""",

    """CREATE TABLE Order_Items (
        order_item_id INT PRIMARY KEY,
        order_id INT,
        product_id INT,
        quantity INT,
        FOREIGN KEY (order_id) REFERENCES Orders(order_id),
        FOREIGN KEY (product_id) REFERENCES Products(product_id)
    );""",

    """CREATE TABLE Shipments (
        shipment_id INT PRIMARY KEY,
        order_id INT,
        shipment_date DATE,
        delivery_date DATE,
        status VARCHAR(50),
        FOREIGN KEY (order_id) REFERENCES Orders(order_id)
    );""",

    """CREATE TABLE Purchase_Orders (
        po_id INT PRIMARY KEY,
        supplier_id INT,
        order_date DATE,
        status VARCHAR(50),
        FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id)
    );""",

    """CREATE TABLE PO_Items (
        po_item_id INT PRIMARY KEY,
        po_id INT,
        product_id INT,
        quantity INT,
        FOREIGN KEY (po_id) REFERENCES Purchase_Orders(po_id),
        FOREIGN KEY (product_id) REFERENCES Products(product_id)
    );""",

    """INSERT INTO Suppliers
    SELECT id, CONCAT('Supplier_', id),
    CASE WHEN id % 3 = 0 THEN 'Pune' WHEN id % 3 = 1 THEN 'Mumbai' ELSE 'Delhi' END,
    CONCAT('supplier', id, '@mail.com')
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) s;""",

    """INSERT INTO Products
    SELECT id + 100, CONCAT('Product_', id),
    CASE WHEN id % 3 = 0 THEN 'Electronics' WHEN id % 3 = 1 THEN 'Furniture' ELSE 'Clothing' END,
    (id * 100) + 500
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) p;""",

    """INSERT INTO Warehouses
    SELECT id, CONCAT('Warehouse_', id), CASE WHEN id % 2 = 0 THEN 'Pune' ELSE 'Mumbai' END
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) w;""",

    """INSERT INTO Customers
    SELECT id, CONCAT('Customer_', id), CASE WHEN id % 2 = 0 THEN 'Pune' ELSE 'Bangalore' END
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) c;""",

    """INSERT INTO Inventory
    SELECT id, (id % 40) + 101, (id % 40) + 1, (id * 5) % 200 + 10
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) i;""",

    """INSERT INTO Orders
    SELECT id + 1000, (id % 40) + 1, DATEADD(DAY, -id, GETDATE()),
    CASE WHEN id % 3 = 0 THEN 'Shipped' WHEN id % 3 = 1 THEN 'Pending' ELSE 'Delivered' END
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) o;""",

    """INSERT INTO Order_Items
    SELECT ROW_NUMBER() OVER (ORDER BY o.order_id), o.order_id,
    (ROW_NUMBER() OVER (ORDER BY o.order_id) % 40) + 101,
    (ROW_NUMBER() OVER (ORDER BY o.order_id) % 5) + 1
    FROM Orders o;""",

    """INSERT INTO Shipments
    SELECT ROW_NUMBER() OVER (ORDER BY o.order_id), o.order_id,
    DATEADD(DAY, -5, o.order_date), DATEADD(DAY, 2, o.order_date),
    CASE WHEN o.order_id % 2 = 0 THEN 'Delivered' ELSE 'In Transit' END
    FROM Orders o;""",

    """INSERT INTO Purchase_Orders
    SELECT id, (id % 40) + 1, DATEADD(DAY, -id, GETDATE()),
    CASE WHEN id % 2 = 0 THEN 'Received' ELSE 'Pending' END
    FROM (SELECT TOP 40 ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS id FROM sys.objects) po;""",

    """INSERT INTO PO_Items
    SELECT ROW_NUMBER() OVER (ORDER BY po.po_id), po.po_id,
    (ROW_NUMBER() OVER (ORDER BY po.po_id) % 40) + 101,
    (ROW_NUMBER() OVER (ORDER BY po.po_id) % 10) + 5
    FROM Purchase_Orders po;"""
]

def setup_db():
    if not SQL_SERVER_CONNECTION_STRING:
        print("Error: SQL_SERVER_CONNECTION_STRING is missing from .env")
        return
        
    engine = create_engine(SQL_SERVER_CONNECTION_STRING)
    try:
        with engine.begin() as conn:
            for statement in SQL_STATEMENTS:
                conn.execute(text(statement))
        print("\n✅ Database Setup Complete! Tables have been dropped, recreated, and loaded with dummy data.")
    except Exception as e:
        print(f"\n❌ Database setup failed:\n\n{e}")

if __name__ == "__main__":
    setup_db()
