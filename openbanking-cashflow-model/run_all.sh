#!/bin/bash
# Chạy toàn bộ chuỗi từ dữ liệu thô tới hệ số và bảng kết quả (CPU, khoảng 5 phút).
set -e
cd "$(dirname "$0")"
python scripts/download_data.py
python src/prep.py
python src/train.py
python src/compare.py
python src/evaluate.py
