
import duckdb
import pandas as pd

con = duckdb.connect("llm.db")

# Best model overall by accuracy
overall = con.execute("""
    SELECT
        m.model_name,
        m.provider,
        ROUND(AVG(b.accuracy), 2) AS avg_accuracy,
        ROUND(AVG(b.latency_ms), 0) AS avg_latency,
        COUNT(*) AS tests_run
    FROM benchmarks b
    JOIN models m ON b.model_id = m.model_id
    GROUP BY m.model_id, m.model_name, m.provider
    ORDER BY avg_accuracy DESC
""").df()

# Cost vs Performance
cost_perf = con.execute("""
    SELECT
        m.model_name,
        m.provider,
        m.input_cost_per_1k,
        ROUND(AVG(b.accuracy), 1) AS accuracy
    FROM models m
    LEFT JOIN benchmarks b ON m.model_id = b.model_id
    GROUP BY m.model_id, m.model_name, m.provider, m.input_cost_per_1k
    ORDER BY m.input_cost_per_1k
""").df()

rows = ""
for _, row in overall.iterrows():
    rows += f"""
        <tr>
            <td>{row['model_name']}</td>
            <td>{row['provider']}</td>
            <td>{row['avg_accuracy']:.1f}%</td>
            <td>{row['avg_latency']:.0f}ms</td>
            <td>{row['tests_run']}</td>
        </tr>
    """

html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>LLM Performance Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; background: #1a1a2e; color: #fff; margin: 0; padding: 20px; }}
        h1 {{ color: #00d4ff; }}
        .cards {{ display: flex; gap: 20px; margin-bottom: 30px; flex-wrap: wrap; }}
        .card {{ background: #16213e; border-left: 4px solid #00d4ff; padding: 20px; flex: 1; min-width: 200px; border-radius: 8px; }}
        .card h3 {{ margin: 0 0 10px; font-size: 14px; color: #888; }}
        .card p {{ margin: 0; font-size: 24px; font-weight: bold; }}
        table {{ width: 100%; border-collapse: collapse; background: #16213e; border-radius: 8px; overflow: hidden; margin-top: 20px; }}
        th {{ background: #0f3460; padding: 12px; text-align: left; color: #00d4ff; }}
        td {{ padding: 11px 12px; border-bottom: 1px solid #0f3460; }}
        tr:hover {{ background: #0f3460; }}
    </style>
</head>
<body>
    <h1>⚡ LLM Model Performance Dashboard</h1>
    
    <div class="cards">
        <div class="card">
            <h3>Best Overall Model</h3>
            <p>{overall.iloc[0]['model_name']}</p>
        </div>
        <div class="card">
            <h3>Accuracy Leader</h3>
            <p>{overall.iloc[0]['avg_accuracy']:.1f}%</p>
        </div>
        <div class="card">
            <h3>Fastest Response</h3>
            <p>{overall.iloc[-1]['avg_latency']:.0f}ms</p>
        </div>
        <div class="card">
            <h3>Total Benchmarks</h3>
            <p>{overall['tests_run'].sum()}</p>
        </div>
    </div>

    <h2>Model Comparison</h2>
    <table>
        <tr>
            <th>Model</th>
            <th>Provider</th>
            <th>Accuracy</th>
            <th>Latency (ms)</th>
            <th>Tests Run</th>
        </tr>
        {rows}
    </table>
</body>
</html>
"""

with open("llm_dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)

print("✅ LLM Dashboard created!")
print("   Open llm_dashboard.html in your browser")