# Mô hình dự báo dòng tiền tháng tới cho Open Banking

Mã nguồn đi kèm Chương 5 của báo cáo đồ án chuyên ngành *"Nghiên cứu và ứng dụng mã hóa đồng cấu dựa trên lưới trong chia sẻ dữ liệu an toàn lượng tử và bảo toàn quyền riêng tư trong Open Banking"* (HCMUT). Repo gồm:

- tiền xử lý dữ liệu giao dịch,
- ước lượng mô hình,
- so sánh với các mô hình khác,
- bộ hệ số đã train.

Phần chạy trên CKKS (mã hóa, suy luận trên bản mã, giải mã) thuộc đồ án tốt nghiệp và **không** nằm trong repo này.

## Mô hình

Với mỗi nhóm giao dịch k, dự báo tháng tới là trung bình có trọng số của 12 tháng gần nhất. Cùng một bộ 12 hệ số được dùng cho cả 5 nhóm, và mô hình không có hệ số tự do:

```
ŷ_k = α_1·x_{k,1} + α_2·x_{k,2} + … + α_12·x_{k,12}        k ∈ {IN_REG, IN_OTH, OUT_FIX, OUT_VAR, OUT_TRF}
```

trong đó x_{k,j} là tổng giao dịch của nhóm k ở tháng t−j, đơn vị nghìn. Hệ số được ước lượng bằng LAD trên Berka, sau khi chia mỗi mẫu cho quy mô dòng tiền của khách hàng. Kết quả nằm trong [`models/alpha.json`](models/alpha.json):

| Tháng | t−1 | t−2 | t−3 | t−4 | t−5 | t−6 | t−7 | t−8 | t−9 | t−10 | t−11 | t−12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| α | 0,1305 | 0,0882 | 0,0804 | 0,0778 | 0,1467 | 0,2303 | 0,1067 | 0,0074 | −0,0088 | −0,0372 | −0,0412 | 0,2097 |

Tổng các hệ số là 0,99.

## Chạy lại

```bash
pip install -r requirements.txt
bash run_all.sh            # CPU, khoảng 1 phút; tự tải dữ liệu vào data/
```

Chạy xong, bạn được đúng bộ hệ số ở trên và mọi số liệu trong Bảng 5.5, 5.6, 6.7, 6.8, 6.9 và Hình 6.2.1 của báo cáo. Kết quả đã chạy sẵn có trong [`results/`](results/) và [`figures/`](figures/).

| Tệp | Mục trong báo cáo | Đầu ra |
|---|---|---|
| `scripts/download_data.py` | 5.1 | `data/berka_trans.asc`, `data/moneydata.csv` (có kiểm tra MD5) |
| `src/prep.py` | 5.2: phân nhóm, cộng theo tháng | `data/*_monthly.parquet` |
| `src/train.py` | 5.3: ước lượng hệ số | `models/alpha.json` |
| `src/compare.py` | 5.4: so sánh và chọn mô hình; thử nghiệm ridge cá nhân ở 5.1 | `results/compare.json` |
| `src/evaluate.py` | 6.x: đánh giá so với thực tế | `results/evaluation.json`, `figures/moneydata_forecast.pdf` |
| `src/common.py` | tạo mẫu, chia dữ liệu, quy mô c, nMAE, WAPE, bộ giải LAD | |

## Kết quả chính (nMAE, càng nhỏ càng tốt)

| Mô hình | Chi tiêu, Berka | Chi tiêu, MoneyData | Thu nhập, Berka | Thu nhập, MoneyData |
|---|---|---|---|---|
| Trung bình 12 tháng (cơ sở) | 0,490 | **0,095** | 0,342 | **0,493** |
| **Bộ lọc dùng chung, LAD (chọn)** | 0,476 | 0,101 | 0,325 | 0,534 |
| Tuyến tính đầy đủ, ridge | 0,462 | 0,219 | 0,380 | 0,465 |
| Tuyến tính đầy đủ, LAD | 0,434 | 0,621 | 0,305 | 1,008 |
| Mạng x², 16 nơ-ron | 0,436 | 0,701 | 0,345 | 0,873 |
| GBDT, 300 cây | **0,390** | 0,228 | 0,340 | 0,586 |
| MLP-ReLU 64–32 | 0,460 | 0,906 | 0,378 | 2,417 |

Berka gồm 7 238 mẫu kiểm tra, là năm 1998 của các tài khoản không dùng để huấn luyện. MoneyData gồm 71 mẫu của một khách hàng Anh mà mô hình chưa từng thấy.

Các mô hình phi tuyến thắng trên Berka nhưng sai nhiều hơn hẳn trên khách hàng mới. Bộ lọc được chọn ngang mức trung bình 12 tháng.

## Chia dữ liệu

Tài khoản Berka được xáo trộn với seed 0 rồi chia 70/15/15 thành huấn luyện / kiểm định / kiểm tra. Các mẫu dùng để ước lượng có tháng mục tiêu đến hết 12/1997; phần kiểm tra là năm 1998 của nhóm tài khoản kiểm tra.

- `compare.py` huấn luyện mọi mô hình trên nhóm huấn luyện (54 813 mẫu). Nhóm kiểm định (12 056 mẫu) chỉ dùng để chọn hệ số phạt ridge.
- `train.py` ước lượng bộ hệ số cuối cùng trên huấn luyện + kiểm định (66 869 mẫu), vì bộ lọc không có siêu tham số. Hai cách cho sai số giống nhau khi làm tròn tới 3 chữ số.

## Dữ liệu

Xem [`data/README.md`](data/README.md). Dữ liệu không được lưu trong repo; `download_data.py` tải từ nguồn gốc.
