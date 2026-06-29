import duckdb

con = duckdb.connect("ecommerce.db")
# Diagnose duplicates
print("=== DUPLICATE CHECK ===")
print(con.execute("""
    SELECT customer_id, COUNT(*) as count
    FROM customers
    GROUP BY customer_id
    HAVING COUNT(*) > 1
    LIMIT 5
""").df())

result = con.execute("""

    WITH deduplicated_orders AS (
        SELECT DISTINCT
            order_id,
            customer_id,
            order_date,
            amount
        FROM orders
    ),

    customer_order_stats AS (
        SELECT
            customer_id,
            COUNT(order_id)        AS total_orders,
            MIN(order_date)        AS first_order,
            MAX(order_date)        AS last_order,
            MAX(order_date) - MIN(order_date) AS active_days
        FROM deduplicated_orders
        GROUP BY customer_id
    ),

    qualified_customers AS (
        SELECT *
        FROM customer_order_stats
        WHERE total_orders >= 3
          AND active_days >= 90
    ),

    churn_candidates AS (
        SELECT
            q.customer_id,
            q.total_orders,
            q.first_order,
            q.last_order,
            DATE '2023-12-01' - q.last_order AS days_since_last_order
        FROM qualified_customers q
        WHERE (DATE '2023-12-01' - q.last_order) >= 90
    )

    SELECT
        c.customer_name,
        cc.total_orders,
        cc.first_order,
        cc.last_order,
        cc.days_since_last_order
    FROM churn_candidates cc
    JOIN customers c ON cc.customer_id = c.customer_id
    ORDER BY cc.days_since_last_order DESC

""").df()

print(result)
print(f"\n🚨 At-risk customers: {len(result)}")