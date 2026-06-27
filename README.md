## RetailMart Data Pipeline

### How to run
1. pip install -r requirements.txt
2. python pipeline.py

### What it does
- Loads sales, product, store data from CSV
- Cleans duplicates and nulls
- Merges and calculates revenue
- Loads to SQLite
- Generates summary report