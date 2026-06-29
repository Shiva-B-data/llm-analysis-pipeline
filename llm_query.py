import duckdb

con = duckdb.connect("llm.db")

result = con.execute("""
    WITH latest_benchmarks AS (
        SELECT
            m.model_name,
            m.provider,
            b.task,
            AVG(b.accuracy) AS avg_accuracy,
            AVG(b.latency_ms) AS avg_latency_ms,
            AVG(b.tokens_per_second) AS avg_speed,
            m.input_cost_per_1k,
            m.output_cost_per_1k,
            ROW_NUMBER() OVER (PARTITION BY b.task ORDER BY AVG(b.accuracy) DESC) AS rank_by_task
        FROM benchmarks b
        JOIN models m ON b.model_id = m.model_id
        WHERE b.test_date >= DATE '2024-09-01'
        GROUP BY m.model_id, m.model_name, m.provider, b.task, m.input_cost_per_1k, m.output_cost_per_1k
    )
    
    SELECT
        model_name,
        provider,
        task,
        ROUND(avg_accuracy, 2) AS accuracy_pct,
        ROUND(avg_latency_ms, 0) AS latency_ms,
        ROUND(avg_speed, 1) AS tokens_per_sec,
        ROUND(input_cost_per_1k, 4) AS input_cost,
        rank_by_task
    FROM latest_benchmarks
    WHERE rank_by_task <= 3
    ORDER BY task, rank_by_task
""").df()

print(result)
print(f"\n✅ Top 3 models per task (by accuracy)")