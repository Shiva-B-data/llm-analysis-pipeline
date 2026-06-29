import duckdb
import pandas as pd

con = duckdb.connect("ecommerce.db")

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

def assign_risk(days):
    if days >= 150:
        return "CRITICAL"
    elif days >= 120:
        return "HIGH"
    else:
        return "MEDIUM"

churn_df["risk_level"] = churn_df["days_since_last_order"].apply(assign_risk)
churn_df["avg_order_value"] = (churn_df["total_spent"] / churn_df["total_orders"]).round(2)

# Build HTML dashboard
total_revenue_at_risk = churn_df["total_spent"].sum()
critical = churn_df[churn_df.risk_level == "CRITICAL"]
high = churn_df[churn_df.risk_level == "HIGH"]
medium = churn_df[churn_df.risk_level == "MEDIUM"]

rows = ""
for _, row in churn_df.iterrows():
    color = {"CRITICAL": "#ff4444", "HIGH": "#ff9900", "MEDIUM": "#f0c040"}[row["risk_level"]]
    rows += f"""
        <tr>
            <td>{row['customer_name']}</td>
            <td>{row['total_orders']}</td>
            <td>${row['total_spent']:,.2f}</td>
            <td>{row['last_order']}</td>
            <td>{row['days_since_last_order']}</td>
            <td>${row['avg_order_value']:,.2f}</td>
            <td><span style="background:{color};color:white;padding:3px 10px;border-radius:12px;font-size:12px">{row['risk_level']}</span></td>
        </tr>
    """

html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Churn Risk Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; background: #f4f6f9; margin: 0; padding: 20px; }}
        h1 {{ color: #2c3e50; }}
        .cards {{ display: flex; gap: 20px; margin-bottom: 30px; }}
        .card {{ background: white; border-radius: 10px; padding: 20px 30px; flex: 1; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .card h2 {{ margin: 0; font-size: 14px; color: #888; }}
        .card p {{ margin: 8px 0 0; font-size: 28px; font-weight: bold; color: #2c3e50; }}
        .critical {{ border-top: 4px solid #ff4444; }}
        .high {{ border-top: 4px solid #ff9900; }}
        .medium {{ border-top: 4px solid #f0c040; }}
        .revenue {{ border-top: 4px solid #27ae60; }}
        table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        th {{ background: #2c3e50; color: white; padding: 12px 15px; text-align: left; font-size: 13px; }}
        td {{ padding: 11px 15px; border-bottom: 1px solid #f0f0f0; font-size: 13px; }}
        tr:hover {{ background: #f9f9f9; }}
    </style>
</head>
<body>
    <h1>🚨 Customer Churn Risk Dashboard</h1>
    <div class="cards">
        <div class="card critical">
            <h2>CRITICAL (150+ days)</h2>
            <p>{len(critical)} customers</p>
        </div>
        <div class="card high">
            <h2>HIGH (120–149 days)</h2>
            <p>{len(high)} customers</p>
        </div>
        <div class="card medium">
            <h2>MEDIUM (90–119 days)</h2>
            <p>{len(medium)} customers</p>
        </div>
        <div class="card revenue">
            <h2>Total Revenue at Risk</h2>
            <p>${total_revenue_at_risk:,.0f}</p>
        </div>
    </div>
    <table>
        <tr>
            <th>Customer</th>
            <th>Total Orders</th>
            <th>Total Spent</th>
            <th>Last Order</th>
            <th>Days Silent</th>
            <th>Avg Order Value</th>
            <th>Risk Level</th>
        </tr>
        {rows}
    </table>
</body>
</html>
"""

with open("dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)

print("✅ Dashboard created!")
print(f"   Total customers at risk: {len(churn_df)}")
print(f"   Revenue at risk: ${total_revenue_at_risk:,.0f}")
print("\n👉 Open dashboard.html in your browser")