# Dữ liệu kiểm thử 200 giao dịch — v2

Dữ liệu giả lập, không phải dữ liệu ngân hàng thật. Giữ nguyên 20 giao dịch v1 và thêm 180: BANK_A tổng 70, BANK_B tổng 130. Danh mục category_v1 được giữ nguyên.

Kỳ minh họa tháng 10/2026, VND nguyên, mỗi bản ghi có một category và direction IN/OUT. Không giả định các nhãn category luôn có trong API ngân hàng thật. Ngân hàng nguồn được giả định phân loại trước khi mã hóa. Không xử lý đối soát chuyển tiền cùng khách, hoàn/hủy, ngoại tệ hoặc phân phối thực của dữ liệu tài chính. Các nhãn và tần suất được tạo để kiểm thử, không phản ánh thống kê thực.

Dữ liệu CSV là plaintext chỉ dùng tại nguồn và để kiểm thử; amount/category/direction sẽ được mã hóa trước khi đến TPP. record_id, date là trường phục vụ kiểm thử, không mặc định chuyển cho TPP. TPP được biết số giao dịch; không áp dụng padding để che số lượng.

- transactions.csv: 200 giao dịch.
- categories.json: danh mục 8 category.
- expected_results.json: tổng và số lượng theo nhóm/ngân hàng.
- baseline.py: Python chuẩn tính lại và so sánh với đáp án, chạy `python baseline.py`.

Không đưa chi phí/độ chính xác CKKS vào kết quả: bộ này là tham chiếu plaintext, không phải benchmark HE hay bằng chứng an toàn. Net flow là tổng vào trừ tổng ra, không phải thu nhập, lợi nhuận hoặc số dư cuối kỳ. Số lượng theo nhóm được dùng để kiểm tra dữ liệu, chưa mặc định là đầu ra tính toán HE.
