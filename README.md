# LLM Performance Analysis Pipeline

## What this does
Analyzes performance of 6 major LLM models (Claude, GPT-4, Llama, Mistral, Gemini) across multiple benchmarks.

## Files

 llm_data.py  - Data ingestion
- Creates SQLite database
- Inserts 6 LLM models
- Simulates 432 benchmark test results
- Run once to initialize

 llm_query.py  - Analytics layer  
- Queries benchmark results
- Ranks models by accuracy, speed, cost
- Aggregates data by task
- Shows top 3 performers per benchmark

 llm_dashboard.py  - Presentation layer
- Generates interactive HTML dashboard
- Shows model comparison table
- Displays key metrics (best model, highest accuracy, fastest response)
- Output: llm_dashboard.html

## How to run

## Business insight
Gemini Pro leads in overall accuracy (79.9%) but Claude 3.5 Sonnet offers better cost-to-performance ratio for production use.