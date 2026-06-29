import duckdb
import random
from datetime import datetime, timedelta

# Create database file on your desktop
con = duckdb.connect("ecommerce.db")

# Create customers table
con.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER,
        customer_name VARCHAR,
        signup_date DATE
    )
""")

# Create orders table
con.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER,
        customer_id INTEGER,
        order_date DATE,
        amount DECIMAL(10,2)
    )
""")

# Generate fake customers
random.seed(42)
customers = []
for i in range(1, 201):
    signup = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 180))
    customers.append((i, f"Customer_{i}", signup.strftime("%Y-%m-%d")))

con.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)

# Generate fake orders
orders = []
order_id = 1

for customer_id in range(1, 201):
    # 80% of customers bought regularly for a while
    if customer_id <= 160:
        num_months = random.randint(3, 6)
        for month in range(num_months):
            for _ in range(random.randint(1, 3)):
                order_date = datetime(2023, 3, 1) + timedelta(days=month*30 + random.randint(0, 28))
                amount = round(random.uniform(20, 300), 2)
                orders.append((order_id, customer_id, order_date.strftime("%Y-%m-%d"), amount))
                order_id += 1

    # 40% of those then went silent (churned)
    if customer_id <= 64:
        pass  # these customers stopped ordering — no recent orders added

    # remaining active customers have recent orders
    elif customer_id <= 160:
        for _ in range(random.randint(1, 3)):
            order_date = datetime(2023, 10, 1) + timedelta(days=random.randint(0, 60))
            amount = round(random.uniform(20, 300), 2)
            orders.append((order_id, customer_id, order_date.strftime("%Y-%m-%d"), amount))
            order_id += 1

con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)

print("✅ Database created successfully!")
print(f"   Customers: {con.execute('SELECT COUNT(*) FROM customers').fetchone()[0]}")
print(f"   Orders: {con.execute('SELECT COUNT(*) FROM orders').fetchone()[0]}")

con.close()