```mermaid
sequenceDiagram
participant C as Client
participant H as Host cấp khóa
participant E as Enclave
participant B as Ngân hàng A và B
participant T as TPP
C->>H: Yêu cầu cấp khóa, kèm khóa nhận của thiết bị và bằng chứng
H->>E: Chuyển nguyên yêu cầu
E->>E: Kiểm tra khóa nhận thuộc đúng khách hàng và yêu cầu còn hiệu lực
alt Không hợp lệ
E-->>H: Từ chối, không xuất gói khóa
H-->>C: Thông báo lỗi
else Hợp lệ
E->>E: Sinh PK, SK, EK và bọc SK cho thiết bị
E-->>H: Ba gói theo vai trò, kèm bằng chứng nguồn
par Giao cho client
H-->>C: Gói SK đã bọc
C->>C: Xác minh gói, mở bọc và lưu SK vào D2
and Giao cho từng ngân hàng
H-->>B: Cùng một PK và ngữ cảnh CKKS
B->>B: Kiểm tra nguồn gói, khách hàng và bộ khóa
and Giao cho TPP
H-->>T: EK và ngữ cảnh CKKS
T->>T: Kiểm tra nguồn gói và bộ khóa
end
end
```
