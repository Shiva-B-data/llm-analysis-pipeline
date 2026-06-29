import duckdb
import random
from datetime import datetime, timedelta

con = duckdb.connect("llm.db")

# Create models table
con.execute("""
    CREATE TABLE IF NOT EXISTS models (
        model_id INTEGER,
        model_name VARCHAR,
        provider VARCHAR,
        release_date DATE,
        context_window INTEGER,
        input_cost_per_1k DECIMAL(6,4),
        output_cost_per_1k DECIMAL(6,4)
    )
""")

# Create benchmark results table
con.execute("""
    CREATE TABLE IF NOT EXISTS benchmarks (
        benchmark_id INTEGER,
        model_id INTEGER,
        task VARCHAR,
        accuracy DECIMAL(5,2),
        latency_ms DECIMAL(8,2),
        tokens_per_second DECIMAL(8,2),
        test_date DATE
    )
""")

# LLM Models data
models = [
    (1, "Claude 3.5 Sonnet", "Anthropic", datetime(2024, 6, 20).date(), 200000, 0.003, 0.015),
    (2, "GPT-4 Turbo", "OpenAI", datetime(2024, 1, 25).date(), 128000, 0.01, 0.03),
    (3, "Llama 3 70B", "Meta", datetime(2024, 4, 18).date(), 8000, 0.0008, 0.001),
    (4, "Mistral Large", "Mistral", datetime(2024, 2, 15).date(), 32000, 0.0008, 0.0024),
    (5, "Gemini Pro", "Google", datetime(2024, 3, 12).date(), 32000, 0.0005, 0.0015),
    (6, "Claude 3 Opus", "Anthropic", datetime(2024, 3, 4).date(), 200000, 0.015, 0.075),
]

con.executemany("INSERT INTO models VALUES (?, ?, ?, ?, ?, ?, ?)", models)

# Benchmark results
benchmark_id = 1
tasks = ["coding", "math", "reasoning", "writing", "translation", "summarization"]

for model_id in range(1, 7):
    for task in tasks:
        for week in range(1, 13):
            test_date = datetime(2024, 1, 1) + timedelta(weeks=week)
            accuracy = random.uniform(65, 95)
            latency = random.uniform(300, 5000)
            tps = random.uniform(10, 150)
            
            con.execute(
                "INSERT INTO benchmarks VALUES (?, ?, ?, ?, ?, ?, ?)",
                (benchmark_id, model_id, task, accuracy, latency, tps, test_date.date())
            )
            benchmark_id += 1

print("✅ LLM benchmark database created")
print(f"   Models: 6")
print(f"   Benchmark results: {benchmark_id - 1}")
con.close()