import duckdb
import pandas as pd

con = duckdb.connect("ecommerce.db")

# Pull churn candidates
churn_df = con.execute("""
    WITH deduplicated_orders AS (
        SELECT DISTINCT order_id, customer_id, order_date, amount
        FROM orders
    ),
    customer_order_stats AS (
        SELECT
            customer_id,
            COUNT(order_id)                    AS total_orders,
            MIN(order_date)                    AS first_order,
            MAX(order_date)                    AS last_order,
            MAX(order_date) - MIN(order_date)  AS active_days,
            SUM(amount)                        AS total_spent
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
            q.total_spent,
            DATE '2023-12-01' - q.last_order AS days_since_last_order
        FROM qualified_customers q
        WHERE (DATE '2023-12-01' - q.last_order) >= 90
    )
    SELECT
        c.customer_name,
        cc.total_orders,
        cc.total_spent,
        cc.first_order,
        cc.last_order,
        cc.days_since_last_order
    FROM churn_candidates cc
    JOIN customers c ON cc.customer_id = c.customer_id
    ORDER BY cc.days_since_last_order DESC
""").df()

# Add a risk score — this is a transformation step
def assign_risk(days):
    if days >= 150:
        return "CRITICAL"
    elif days >= 120:
        return "HIGH"
    elif days >= 90:
        return "MEDIUM"

churn_df["risk_level"] = churn_df["days_since_last_order"].apply(assign_risk)

# Add potential revenue recovery column
churn_df["avg_order_value"] = (churn_df["total_spent"] / churn_df["total_orders"]).round(2)

# Export to CSV
churn_df.to_csv("churn_report.csv", index=False)

print(churn_df[["customer_name", "total_spent", "days_since_last_order", "risk_level", "avg_order_value"]])
print(f"\n✅ Pipeline complete. {len(churn_df)} customers exported to churn_report.csv")
print(f"   CRITICAL: {len(churn_df[churn_df.risk_level == 'CRITICAL'])}")
print(f"   HIGH:     {len(churn_df[churn_df.risk_level == 'HIGH'])}")
print(f"   MEDIUM:   {len(churn_df[churn_df.risk_level == 'MEDIUM'])}")