#!/bin/bash
# Chạy toàn bộ chuỗi từ dữ liệu thô tới hệ số và bảng kết quả (CPU, khoảng 1 phút).
# Dừng ngay ở bước đầu tiên bị lỗi. Các tệp kết quả cũ được xóa trước khi chạy,
# nên nếu chuỗi dừng giữa chừng sẽ không còn kết quả cũ nào bị nhầm là kết quả mới.
set -euo pipefail
cd "$(dirname "$0")"
rm -f data/*_monthly.parquet models/alpha.json results/*.json figures/moneydata_forecast.*
python scripts/download_data.py
python src/prep.py
python src/train.py
python src/compare.py
python src/evaluate.py
