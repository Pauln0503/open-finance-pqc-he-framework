from pathlib import Path
import csv, json
ROOT = Path(__file__).resolve().parent

def aggregate(rows):
    cats = json.loads((ROOT / "categories.json").read_text())["categories"]
    result = {
        "transaction_count": 0,
        "total_in_vnd": 0,
        "total_out_vnd": 0,
        "by_category": {c["code"]: {"count": 0, "in_vnd": 0, "out_vnd": 0} for c in cats},
        "by_bank": {}
        }
    for row in rows:
        amount = int(row["amount_vnd"])
        category, direction = row["category"], row["direction"]
        assert amount >= 0 and direction in ("IN", "OUT")
        assert category in result["by_category"]
        result["transaction_count"] += 1
        result["total_" + direction.lower() + "_vnd"] += amount
        item = result["by_category"][category]
        item["count"] += 1
        item[direction.lower() + "_vnd"] += amount
        bank = result["by_bank"].setdefault(row["bank_id"], {"count": 0, "in_vnd": 0, "out_vnd": 0})
        bank["count"] += 1
        bank[direction.lower() + "_vnd"] += amount
    result["net_flow_vnd"] = result["total_in_vnd"] - result["total_out_vnd"]
    return result

if __name__ == "__main__":
    with (ROOT / "transactions.csv").open(newline="", encoding="utf-8") as f:
        result = aggregate(list(csv.DictReader(f)))
    expected = json.loads((ROOT / "expected_results.json").read_text())
    assert result == expected, "Plaintext results differ from reference"
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("PASS: plaintext totals match expected_results.json")
