# Nhiệm vụ 2 — Dữ liệu và đáp án plaintext v1

Dữ liệu hoàn toàn giả lập do nhóm thiết kế, không phải sao kê thật hay dữ liệu trích từ ngân hàng. Các nhãn tuân theo category_v1 đã chốt trong cuộc trao đổi; không tuyên bố là enum bắt buộc của ISO/CDR/Thông tư 64.

## Quy ước thử nghiệm

- Một khách hàng giả lập, hai ngân hàng BANK_A và BANK_B; chạy riêng từng ngân hàng hoặc gộp để kiểm tra tổng. Đây là bộ dữ liệu thử, không phải thay đổi kiến trúc khóa.
- Kỳ báo cáo minh họa: 2026-10-01 đến hết 2026-10-31; tất cả bản ghi đã hoàn tất; không hoàn/hủy, không đổi ngoại tệ.
- VND nguyên, amount_vnd >= 0; direction là IN/OUT xét từ tài khoản thanh toán của khách hàng.
- Mỗi bản ghi có một category. Gốc/lãi/phí được giả định có thông tin phân biệt rõ ở hệ thống nguồn. Không giải quyết phát hiện/chấm nhãn nghiệp vụ.
- Không đối soát chuyển khoản nội bộ giữa tài khoản. Không gọi dòng tiền vào là thu nhập, hay dòng tiền ra là chi tiêu tiêu dùng.
- Không padding nhằm giấu số lượng: TPP được biết số lượng giao dịch.
- Amount, category và direction là plaintext trong bộ dữ liệu kiểm thử này để đối chiếu. Trong thiết kế HE, ba trường này phải được mã hóa trước khi tới TPP.
- record_id và date chỉ phục vụ truy vết ví dụ tại phía nguồn/kiểm thử; không mặc định gửi ngày giao dịch chính xác hoặc ID này cho TPP. TPP biết ngân hàng nguồn và khoảng thời gian truy vấn.

## Nội dung

- transactions.csv: 20 giao dịch, 8 category.
- categories.json: thứ tự ID 0–7 cố định cho category_v1; chưa quyết định packing CKKS.
- expected_results.json: tổng toàn bộ, tổng IN/OUT từng category; số đếm và tổng từng ngân hàng để kiểm tra.
- baseline.py: tính tổng bằng Python chuẩn, không cần cài thư viện. Chạy `python baseline.py` trong thư mục này.

## Kết quả phải kiểm tra

1. Tổng IN và OUT bằng tổng các category tương ứng.
2. Tổng từng ngân hàng cộng lại bằng tổng gộp.
3. Category không có tiền vào phải trả về 0, không mất category.
4. T05/T06 trùng category, chiều và số tiền nhưng là hai bản ghi khác nhau; phải tính cả hai.
5. T15/T16 và T18/T19 cũng là đầu vào lặp qua hai ngân hàng; giữ riêng từng lần mã hóa sau này. Ciphertext khác nhau không tự nó là chứng minh bảo mật.
6. Net flow = IN - OUT, là biến động ròng của các dòng ghi nhận được chọn; không phải số dư cuối kỳ hay lợi nhuận.
7. Số đếm trong đáp án dùng để debug/kiểm tra, chưa thêm yêu cầu HE đếm theo category vào workload.

## Giới hạn

20 bản ghi chỉ kiểm tra chức năng bước đầu, chưa là benchmark hoặc chứng minh an toàn. Sai số CKKS và tham số sẽ được chọn ở nhiệm vụ 3/4. Các số 0 trong đáp án là số 0 toán học; HE gần đúng sẽ kiểm tra theo ngưỡng sai số được xác định sau.
