# Research Scope Brief — v0.1

**Dự án:** Privacy-Preserving Financial Analytics in Open Banking Using CKKS  
**Ngày cập nhật:** 28/10/2026 · **Trạng thái:** Working scope (chưa phải kiến trúc/threat model hoàn chỉnh)

## 1. Bài toán & mục tiêu

Trong Open Banking, TPP cần phân tích lịch sử giao dịch nhưng không nhất thiết phải xem dữ liệu gốc. Nghiên cứu thử nghiệm **Lattice-based homomorphic encryption** để TPP tính thống kê trên ciphertext, sau đó đánh giá **tính riêng tư của dữ liệu đầu vào, độ chính xác và chi phí hệ thống**. Đây là nghiên cứu ứng dụng/đánh giá.

## 2. Thành phần & ranh giới hệ thống

| Thành phần                              | Trách nhiệm                                                                                                                |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| **Customer/Client**                     | Tạo cặp khóa CKKS, giữ **secret key** và cung cấp public/evaluation keys cho Provision Server.                             |
| **Bank**                                | Đọc giao dịch, mã hóa giao dịch và biểu diễn của category/type bằng *key*public key của Customer\*\*.                      |
| **TPP**                                 | Nhận **ciphertext** và các **eval keys** cần thiết, tính thống kê đồng cấu.                                                |
| **Provisioning Server/KMS** _(dự kiến)_ | Phân phối public key cho các banks được chỉ định và evaluation keys cho TPP; không giữ secret key trong phương án ưu tiên. |

**Topology ban đầu:** 1 Customer – 1 Bank – 1 TPP; multi-bank là hướng mở rộng.

## 3. Luồng xử lý dự kiến

1. Customer cấp quyền cho tác vụ và tạo CKKS keys; phân phối các khóa cần thiết.
2. Bank chuẩn hóa dữ liệu, mã hóa **amount** và **category/type** (mã hóa vector one-hot [0,0,0,1,1,0,1]).
3. Bank gửi ciphertext tới TPP qua **kênh truyền an toàn dưới sự đảm bảo của TLS**.
4. TPP tính các thông tin cần thiết.
5. Customer nhận ciphertext kết quả, giải mã và hiển thị thống kê.

## 4. Threat model sơ bộ

- **Tài sản bảo vệ:** số tiền, loại giao dịch.
- **Đối thủ chính:** TPP _honest-but-curious_ (tuân thủ giao thức nhưng cố suy luận dữ liệu).
- **Trust boundaries:** Bank–TPP, TPP–Client, và kênh phân phối khóa nếu có.

- **Residual risks:** metadata, suy luận từ kết quả, rò rỉ khóa; chưa bảo đảm chống TPP chủ động sửa kết quả hoặc thông đồng.

## 5. Giới hạn nghiên cứu

| **In scope**                                                                                 | **Out of scope**                                                  |
| -------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| CKKS cho tổng hợp/thống kê giao dịch; bảo vệ cả amount lẫn category/type                     | Credit scoring, AI training, tự thiết kế HE scheme                |
| Prototype luồng Bank–TPP–Client; benchmark độ chính xác, latency, RAM/CPU và ciphertext size | Multi-key HE (Phú khảo sát độc lập), hệ thống ngân hàng thật      |
| DFD, trust boundaries, đánh giá rủi ro còn lại                                               | GRC; JWT/OAuth/FAPI đầy đủ; triển khai PQC-TLS như đóng góp chính |

**In scope**

- FHE bảo vệ transaction amount và type của chúng, hỗ trợ tính toán phép cộng, nhân và

## 6. Research question, đầu ra & điểm chưa chốt

**RQ:** TPP có thể thống kê dữ liệu giao dịch đã mã hóa mà không thấy amount/category của từng giao dịch, với **sai số và overhead** như thế nào so với plaintext?

**Đầu ra:** DFD Level 0/1, threat model sơ bộ, demo CKKS và bảng so sánh kết quả/hiệu năng. **Giai đoạn 1 (cuối 12/2026–đầu 01/2027):** thiết kế + script CKKS tối thiểu. **Giai đoạn 2 (đầu 06/2027):** tích hợp các server và benchmark.

**Cần quyết định:** encoding và phép tính trên category/type mã hóa; có tích hợp Provisioning Server từ đầu hay không; cách mô phỏng consent tối thiểu.
