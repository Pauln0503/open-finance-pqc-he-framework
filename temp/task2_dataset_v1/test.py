import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

if __name__ == "__main__":
    with (ROOT / "transactions.csv").open(newline="", encoding="utf-8") as f:
        result = list(csv.DictReader(f))
    print(result)