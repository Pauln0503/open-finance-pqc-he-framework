# Mô hình đe dọa STRIDE cho hệ thống dự báo dòng tiền đa ngân hàng

## Tóm tắt

Nhà cung cấp bên thứ ba (TPP) biết khách hàng chọn những ngân hàng nào, khoảng thời gian cần phân tích và thời điểm yêu cầu dự báo. Một TPP tuân thủ giao thức nhưng tò mò vẫn có thể quan sát các thông tin này. Nếu metadata lưu để truy xuất kết quả cho phép liên kết nhiều yêu cầu, TPP có thể nhận biết thói quen sử dụng dịch vụ của khách hàng. Mức độ suy luận về tình hình tài chính phụ thuộc vào các trường thông tin được quan sát và thời gian lưu trữ.

Quyết định đầu tiên về cấp khóa là cách Enclave xác minh khóa dùng để bọc secret key CKKS thuộc về thiết bị của đúng khách hàng. Nếu Host thay thế khóa nhận và Enclave chấp nhận khóa đó, secret key có thể được bọc đúng thuật toán nhưng dành cho sai người nhận. Với chức năng xem lại kết quả, cần xác định metadata tối thiểu để tìm kết quả và thời gian Client phải giữ từng phiên bản secret key để giải mã các kết quả còn được lưu.

## Phạm vi và bằng chứng

Phân tích dựa trên mô tả kiến trúc được cung cấp, bao gồm cấp khóa, suy luận trên dữ liệu mã hóa và thiết kế lưu kết quả đang được xem xét. Client, Bank và Enclave được tin cậy. Host nằm ngoài ranh giới tin cậy của Enclave. TPP tuân thủ giao thức nhưng có thể phân tích thông tin quan sát được. Kênh truyền an toàn, consent và authorization hợp lệ được coi là các giả định. TPP không nhận secret key hoặc kết quả đã giải mã. Mục X1 mở rộng phân tích sang TPP độc hại.

Tất cả các phát hiện là **đe dọa kiến trúc tiềm ẩn** dựa trên thiết kế được mô tả. Chưa đánh giá mã nguồn, triển khai hay hành vi thực tế.

| Mã | Bằng chứng từ mô tả kiến trúc |
| --- | --- |
| D1 | Tổng quan thành phần giao Client giữ khóa, Bank tiền xử lý giao dịch, TPP thực hiện inference và Enclave sinh, bọc khóa. |
| D2 | Các bước cấp khóa 1–4 quy định khóa nhận của thiết bị, kiểm tra và bọc trong Enclave, phân phối và xác minh gói khóa, lưu SK cục bộ. Máy chủ cấp phát không lưu bản sao SK. |
| D3 | Các bước dự báo 1–6 quy định danh sách Bank và khoảng thời gian, mã hóa bằng public key chung của khách hàng, hồi quy tuyến tính và giải mã tại Client. |
| D4 | Thiết kế lưu trữ dự kiến giữ ciphertext kết quả và metadata truy xuất tại TPP, xử lý đầu vào trong bộ nhớ và cho phép Client xem lại kết quả. |
| D5 | Các giả định bảo mật xác định các bên được tin cậy, kênh truyền, consent, authorization và mô hình đối phương của TPP. |
| D6 | Các vấn đề chưa quyết định gồm xác thực danh tính, bọc và xác minh gói khóa, attestation, vòng đời và tái sử dụng khóa, đặc trưng đầu vào, metadata và thời gian lưu trữ. |

## Kiến trúc và luồng dữ liệu

```mermaid
flowchart LR
  subgraph ClientDomain["Thiết bị khách hàng được tin cậy"]
    C["Client và nơi lưu SK cục bộ"]
  end
  subgraph Provisioning["Máy chủ cấp phát khóa"]
    H["Host ngoài ranh giới tin cậy của Enclave"]
    subgraph EnclaveDomain["Enclave được tin cậy"]
      E["Sinh khóa và bọc SK"]
    end
  end
  subgraph Banks["Miền tin cậy của từng Bank"]
    B["Dịch vụ Bank và kho giao dịch"]
  end
  subgraph TPPDomain["TPP tuân thủ giao thức nhưng tò mò"]
    T["Dịch vụ dự báo và lịch sử"]
    R["Kho kết quả dự kiến"]
  end
  C -->|"F1 · Yêu cầu cấp khóa và khóa nhận của thiết bị"| H
  H -->|"F2 · Chuyển yêu cầu cấp khóa"| E
  E -->|"F3 · Các gói khóa, gồm SK đã bọc"| H
  H -->|"F4a · SK đã bọc và ngữ cảnh"| C
  H -->|"F4b · PK khách hàng và ngữ cảnh"| B
  H -->|"F4c · Evaluation keys và ngữ cảnh"| T
  C -->|"F5 · Yêu cầu dự báo, danh sách Bank và kỳ phân tích"| T
  T -->|"F6 · Yêu cầu dữ liệu khách hàng"| B
  B -->|"F7 · Đặc trưng đã mã hóa"| T
  T -->|"F8 · Kết quả dự báo đã mã hóa"| C
  T -->|"F9 · Ciphertext kết quả và metadata truy xuất"| R
  C -->|"F10 · Yêu cầu xem lịch sử"| T
  R -.->|"F11 · Bản ghi được chọn, suy luận"| T
  T -.->|"F12 · Ciphertext kết quả cũ, suy luận"| C
```

**Cấp khóa (F1–F4c, D1–D2).** Enclave sinh public key (PK), secret key (SK) và evaluation keys (EK). Host phân phối các gói khóa. Mỗi bên nhận xác minh gói tương ứng. SK dạng rõ chỉ tồn tại trong Enclave khi sinh và bọc khóa, và trên Client sau khi mở bọc.

**Dự báo (F5–F8, D3).** Mỗi Bank thấy dữ liệu giao dịch gốc và các đặc trưng do mình tạo ra. TPP giữ mô hình đã huấn luyện và EK, thấy thông tin yêu cầu cần thiết để điều phối, rồi thực hiện inference trên các đầu vào mã hóa tương thích từ các Bank. Client giải mã và hiển thị dự báo.

**Lịch sử (F9–F12, D4).** Kho dự kiến tại TPP lưu ciphertext kết quả và metadata. Đường tra cứu nội bộ và trả kết quả được suy luận từ chức năng xem lại. D6 chưa xác định cơ chế xác thực danh tính và các trường được lưu.

## Các đe dọa kiến trúc tiềm ẩn

| Mã và nhóm STRIDE | Luồng, điều kiện và hậu quả | Biện pháp và điều kiện chấp nhận |
| --- | --- | --- |
| **T1 · Giả mạo, lộ thông tin** | **F1–F4a, D2/D5/D6.** Nếu Enclave chấp nhận khóa nhận của thiết bị chỉ dựa trên thông tin Host cung cấp, khóa bị thay thế có thể khiến SK của khách hàng được bọc cho người nhận khác. Người có khóa mở bọc tương ứng và gói khóa có thể lấy SK. | Ràng buộc khách hàng đã xác thực, khóa nhận của thiết bị và yêu cầu cấp khóa mới trong bằng chứng được Enclave xác minh. Yêu cầu chứng minh quyền sở hữu khóa nhận trong cùng ngữ cảnh. Enclave phải từ chối khóa bị thay thế và yêu cầu đăng ký bị phát lại trước khi cấp gói khóa. |
| **T2 · Sửa đổi, giả mạo** | **F3–F4c, D2/D6.** Các bên xác minh gói khóa nhưng nội dung ràng buộc chưa được xác định. Nếu gói hợp lệ có thể bị gán sang khách hàng, vai trò hoặc phiên bản khác, Bank có thể mã hóa bằng sai PK hoặc TPP dùng EK không tương thích. Lộ dữ liệu còn phụ thuộc vào việc đối phương có ciphertext và SK tương ứng. | Xác thực bản ghi cấp khóa gắn với danh tính Enclave được chấp thuận. Ràng buộc nội dung, mục đích, bên nhận, khách hàng hoặc mã tham chiếu phù hợp, phiên bản bộ khóa và ngữ cảnh CKKS. Mỗi bên phải từ chối gói sai khách hàng, sai vai trò hoặc phiên bản không được phép. |
| **T3 · Lộ thông tin** | **F5–F7 và F9–F12, D3–D6.** TPP thấy danh sách Bank và kỳ phân tích khi hệ thống hoạt động bình thường. Nếu mã định danh, thời điểm hoặc các trường lưu trữ liên kết được các yêu cầu, TPP có thể gắn nhiều lần dự báo với một khách hàng. Khả năng suy luận tài chính phụ thuộc vào các trường thực tế. | Liệt kê các trường TPP thấy khi xử lý và tập con được lưu. Xác định mục đích truy xuất và thời hạn của từng trường lưu trữ. Chứng minh có thể tìm kết quả với schema tối thiểu và ghi nhận các khả năng liên kết còn lại trong lúc xử lý và sau khi hết hạn lưu. |
| **T4 · Sửa đổi** | **F6–F8, D3/D6.** Một phản hồi xác thực thuộc công việc khác, hoặc vector đặc trưng sai đơn vị, thứ tự hay cách bố trí slot, có thể tạo dự báo có vẻ hợp lý cho đầu vào sai. Sai lệch này có thể xảy ra ngay cả khi Bank đáng tin cậy và TPP trung thực. | Ràng buộc từng phản hồi với công việc, Bank, mã tham chiếu khách hàng, kỳ phân tích, phiên bản khóa và schema đặc trưng. Quy định đơn vị, bố trí slot, scale và sai số chấp nhận được. Từ chối dữ liệu không khớp hoặc thiếu Bank bắt buộc. Trường hợp tham chiếu đa ngân hàng phải khớp kết quả tính trên bản rõ trong phạm vi sai số đã thống nhất. |
| **T5 · Nâng đặc quyền, lộ thông tin** | **F10–F12, D4–D6.** Người có quyền xem lịch sử của mình có thể nhận bản ghi của khách hàng khác nếu chức năng tra cứu không kiểm tra quyền sở hữu. Sự tồn tại của kết quả, thời điểm hoặc metadata trả về có thể tiết lộ hoạt động dù người đó không giải mã được ciphertext. | Giới hạn danh sách và truy xuất theo khách hàng đã xác thực và bản ghi được phép. Khi yêu cầu kết quả của khách hàng khác, người dùng không được nhận bản ghi hoặc phản hồi làm lộ sự tồn tại của bản ghi đó. |
| **T6 · Từ chối dịch vụ** | **F4a và F9–F12, D2/D4/D6.** Mất SK khả dụng duy nhất khiến kết quả tương ứng không đọc được. Việc xoay khóa cũng gây hậu quả này nếu Client xóa SK cũ trong khi kết quả vẫn còn cho phép truy xuất. | Gắn từng kết quả với phiên bản khóa và điều chỉnh thời gian giữ khóa tại Client theo thời hạn xem lịch sử. Kiểm tra truy xuất sau khi xoay khóa và xác định thông báo cho Client khi khóa cần thiết đã mất vĩnh viễn. |
| **T7 · Từ chối dịch vụ** | **F5–F8, D3/D4.** Khoảng thời gian được phép quá lớn, số Bank trong yêu cầu hoặc số công việc đồng thời có thể làm cạn năng lực tiền xử lý của Bank, bộ nhớ hoặc tài nguyên tính toán của TPP. Xử lý đầu vào trong bộ nhớ khiến tải đồng thời ở mức đỉnh trở nên quan trọng. | Giới hạn chi phí mỗi công việc và số công việc đồng thời. Xác định ảnh hưởng của việc Bank hết thời gian chờ đối với dự báo. Ở các giới hạn hỗ trợ, kiểm tra khách hàng khác vẫn có tài nguyên và công việc hết thời gian chờ giải phóng tài nguyên. |
| **T8 · Chối bỏ** | **F1–F4c và F9–F12, D2/D4/D6.** Nếu không có bản ghi quy trách nhiệm cho việc cấp khóa và truy xuất, người vận hành có thể không giải quyết được tranh chấp về thiết bị dự kiến nhận gói khóa hoặc danh tính yêu cầu kết quả cũ. Phạm vi kiểm toán chưa được xác định. | Ghi các sự kiện cấp khóa và truy cập có bảo vệ toàn vẹn, gồm mã tham chiếu phù hợp, phiên bản và kết quả. Kiểm tra người rà soát được ủy quyền có thể giải quyết tranh chấp mà không cần ghi SK, đặc trưng giao dịch hoặc dự báo đã giải mã. Đưa các trường kiểm toán vào đánh giá thời hạn lưu ở T3. |

### Phạm vi mở rộng — TPP độc hại

**X1 · Sửa đổi (F7–F8 và F11–F12, D3–D5).** TPP không tuân thủ giao thức có thể trả ciphertext cũ hoặc kết quả tính từ đầu vào hay hệ số khác. Client giải mã thành công không chứng minh phép tính nào đã tạo ra ciphertext. Ràng buộc phản hồi với công việc và phiên bản mô hình giúp phát hiện nhầm lẫn thông thường. Chữ ký của TPP xác định bên ký, nhưng TPP cũng có thể ký một kết quả sai. Nếu cần bảo đảm tính đúng đắn trước TPP độc hại, cần xác định bằng chứng có thể kiểm chứng độc lập, ràng buộc đầu vào, mô hình và đầu ra. Trong phạm vi cơ sở, tính đúng đắn phụ thuộc vào giả định TPP thực hiện trung thực.

## Các quyết định cần xác nhận

| Mã | Bên phụ trách và quyết định | Phát hiện liên quan |
| --- | --- | --- |
| **A1** | **Nhóm cấp khóa và Client.** Đặc tả quy trình đăng ký thiết bị và attestation. Xác định bên xác thực khách hàng và thiết bị, bên kiểm tra danh tính và tính mới của Enclave, và bằng chứng ràng buộc khóa nhận qua Host. | T1, T2 |
| **A2** | **Nhóm mật mã và Client.** Đặc tả bọc và xác minh gói khóa, phạm vi tái sử dụng khóa giữa các Bank và công việc, mã phiên bản, xoay khóa, ngừng sử dụng và xử lý mất thiết bị. Quy định thời gian mỗi phiên bản phải hỗ trợ giải mã lịch sử. | T1, T2, T6 |
| **A3** | **Nhóm TPP và quyền riêng tư.** Kiểm kê các trường xuất hiện khi xử lý, được lưu và ghi log. Quy định kiểm tra quyền sở hữu khi tra cứu và lịch xóa. Làm rõ cách xử lý tệp tạm, crash dump và hệ thống quan sát để bảo đảm đầu vào chỉ được xử lý trong bộ nhớ. | T3, T5, T8 |
| **A4** | **Nhóm Bank và mô hình.** Thống nhất đặc tả có phiên bản cho đặc trưng và ngữ cảnh CKKS, các Bank bắt buộc tham gia, sai số số học và trường hợp tham chiếu đa ngân hàng. | T2, T4 |
| **A5** | **Nhóm vận hành dịch vụ.** Quy định giới hạn công việc và xử lý đồng thời, hành vi khi hết thời gian chờ và bằng chứng cần thiết để điều tra tranh chấp cấp khóa và truy cập lịch sử. | T7, T8 |

## Phạm vi bao phủ và phụ thuộc giữa các thành phần

Phân tích xem xét đủ sáu nhóm STRIDE đối với cấp khóa, inference và truy xuất lịch sử. Đánh chặn mạng, consent không hợp lệ, xâm nhập các thiết bị hoặc thành phần được tin cậy và huấn luyện mô hình nằm ngoài phạm vi cơ sở. Ràng buộc danh tính các bên và kiểm tra quyền sở hữu bản ghi trong một yêu cầu hợp lệ vẫn thuộc phạm vi. Đánh giá mức cô lập của Enclave, độ mạnh tham số CKKS và hành vi triển khai cần thêm bằng chứng ngoài mô tả hiện có.

**T2 và T4** đòi hỏi hai kiểm tra trước inference. Ciphertext phải thuộc đúng khách hàng và bộ khóa tương thích, đồng thời mỗi Bank phải mã hóa các đặc trưng theo đúng ý nghĩa và bố trí mà mô hình yêu cầu. **T3 và T6** gắn quyền riêng tư và tính khả dụng với chính sách lưu lịch sử. Với mỗi kết quả được lưu, cần quy định metadata tối thiểu để truy xuất và khoảng thời gian Client có thể giải mã kết quả.
