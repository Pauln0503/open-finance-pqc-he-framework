# KẾ HOẠCH HAI GIAI ĐOẠN — CKKS CHO PHÂN TÍCH LỊCH SỬ GIAO DỊCH OPEN BANKING

**Người thực hiện:** Đạt  
**Ngày lập:** 27/10/2026  
**Phương án đã chốt:** B — thiết kế kèm thử nghiệm nhỏ, sau đó tích hợp và đánh giá.  
**Giai đoạn 1:** Đồ án chuyên ngành, 2 tín chỉ; dự kiến báo cáo cuối 12/2026 hoặc đầu 01/2027.  
**Giai đoạn 2:** Đồ án tốt nghiệp, 4 tín chỉ; dự kiến bảo vệ đầu 06/2027.

> Đây là kế hoạch thực hiện đề xuất theo các mốc Đạt cung cấp, không phải lịch hoặc yêu cầu chính thức của khoa. Mốc nội bộ được đặt sớm để có thời gian sửa và chuẩn bị bảo vệ. Giờ làm việc là dự toán lập kế hoạch, không phải quy đổi từ tín chỉ.

## 1. Đích nghiên cứu và phân bố công sức

**Đích nghiên cứu:** thiết kế và đánh giá cách sử dụng CKKS để TPP thống kê lịch sử giao dịch mà không được đọc số tiền và loại của từng giao dịch, trong mô hình TPP honest-but-curious.

| Thành phần                | Vai trò trong kế hoạch                                                                                           |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| CKKS và bảo mật dữ liệu   | Trọng tâm: biểu diễn dữ liệu, mục tiêu bí mật, thông tin lộ, tham số, triển khai và đánh giá                     |
| Open Banking đa ngân hàng | Bối cảnh: nguồn dữ liệu, bên xử lý, người nhận kết quả, trust boundary                                           |
| Thống kê                  | Workload cơ bản: tổng chi tiêu và tổng theo loại; client giải mã rồi tính tỷ lệ/vẽ biểu đồ                       |
| Provisioning              | Hạ tầng phân phối khóa, tham số và thông tin phiên bản, với quyền của từng bên được xác định                     |
| PQC                       | Phân tích an toàn của lớp CKKS theo giả định và tham số; không suy rộng thành bảo đảm hậu lượng tử toàn hệ thống |
| GRC                       | Ngoài phạm vi của kế hoạch này                                                                                   |

Đóng góp dự kiến là kiến trúc có lập luận bảo mật, prototype tái lập được và đánh giá có kiểm soát. Chưa tuyên bố tính mới ở mức công bố, thuật toán CKKS mới hoặc bảo đảm an toàn đã được chứng minh.

**Không mở lại trong hai giai đoạn:** dự báo dòng tiền, credit scoring/huấn luyện AI, đối soát chuyển khoản nội bộ, tích hợp ngân hàng thật/OBP-API, triển khai đầy đủ OAuth/FAPI, multi-key/threshold HE, ZKP, nghiên cứu key management sản xuất.

## 2. Mốc tổng thể

| Mốc                                  | Hạn nội bộ đề xuất       | Điều cần đạt                                                         |
| ------------------------------------ | ------------------------ | -------------------------------------------------------------------- |
| M0 — Chốt dữ liệu và mục tiêu bảo vệ | 08/11/2026               | Workload, bảng trường dữ liệu, người giải mã và vai trò provisioning |
| M1 — Chọn thiết kế CKKS              | 22/11/2026               | So sánh biểu diễn, threat model v1, cấu hình ban đầu có căn cứ       |
| M2 — Có thử nghiệm chức năng         | 06/12/2026               | Script CKKS chạy đúng bộ kiểm tra và số đo sơ bộ                     |
| M3 — Đóng gói chuyên ngành           | **20/12/2026**           | Báo cáo, mã nguồn, kết quả, slide và demo sẵn sàng                   |
| Cửa sổ bảo vệ chuyên ngành           | Cuối 12/2026–đầu 01/2027 | Sửa theo phản hồi, diễn tập và bảo vệ theo lịch khoa                 |
| M4 — Luồng tích hợp cơ bản           | 21/02/2027               | Bank–TPP–Client và provisioning chạy được                            |
| M5 — Đóng băng thiết kế thí nghiệm   | 21/03/2027               | Luồng đa ngân hàng, kiểm tra bảo mật, baseline và pilot hoàn tất     |
| M6 — Hoàn thành thực nghiệm chính    | **25/04/2027**           | Dữ liệu đo, phân tích và giới hạn đã rõ                              |
| M7 — Sẵn sàng nộp/bảo vệ tốt nghiệp  | **23/05/2027**           | Báo cáo hoàn chỉnh, mã tái lập, slide và demo dự phòng               |
| Cửa sổ bảo vệ tốt nghiệp             | Đầu 06/2027              | Chỉ sửa lỗi, luyện trình bày và xử lý yêu cầu hội đồng               |

Nếu báo cáo chuyên ngành lùi sang tháng 1, vẫn giữ M3 vào 20/12. Phần thời gian thêm dành cho sửa và củng cố bằng chứng, không tự động thêm tính năng.

## 3. Các quyết định phải xử lý sớm

Kế hoạch không ngầm coi các điểm dưới đây đã được chốt.

| Quyết định                  | Phương án xuất phát đề xuất                                                                                                | Hạn xử lý  |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ---------- |
| Ai xác định loại giao dịch? | Có sẵn trong database ngân hàng                                                                                            | Đã quyết   |
| “Giấu type” nghĩa là gì?    | TPP có thể biết danh mục loại, nhưng không biết loại của từng giao dịch và không được nhận nhãn nhóm công khai             | 08/11      |
| Ai được giải mã?            | Giữ định hướng client giải mã; xác nhận provisioning có được nắm secret key hay không                                      | 08/11      |
| Ai sinh và phân phối khóa?  | Đề xuất client sinh khóa, provisioning phân phối public/evaluation material có ràng buộc chủ sở hữu                        | 08/11      |
| Dữ liệu thử nghiệm          | Dữ liệu tổng hợp, một đơn vị tiền tệ, các giao dịch chi đã được xác định; ghi rõ cách xử lý hoàn tiền/dữ liệu thiếu        | 01/11      |
| Metadata công khai          | Liệt kê riêng số giao dịch, thời gian, nguồn ngân hàng, kích thước batch và job ID                                         | 08/11      |
| Cách biểu diễn loại         | So sánh tối đa hai cách, rồi chọn một cách chính                                                                           | 22/11      |
| Kênh truyền                 | Giữ định hướng bảo vệ payload bằng AES-256-GCM; chọn cơ chế triển khai, xác thực và provisioning phù hợp trong giai đoạn 2 | 24/01/2027 |

Nếu KMS giữ hoặc có thể sử dụng secret key HE, phải cập nhật trust model: không tiếp tục phát biểu rằng chỉ client có khả năng giải mã. Việc dùng tên “KMS” không tự quyết định quyền của thành phần này.

## 4. Giai đoạn 1 — Đồ án chuyên ngành

### 4.1. Mức hoàn thành cần hướng tới

Cuối giai đoạn 1, Đạt cần trình bày được:

1. Bài toán cụ thể, lý do chọn CKKS và mục tiêu bảo vệ.
2. TPP được biết gì, không được biết gì và các giả định cần giữ.
3. Dữ liệu được biểu diễn thế nào để tính tổng theo loại mà không công khai loại của từng giao dịch.
4. Thử nghiệm chạy được phép tính đã chọn; kết quả giải mã đối chiếu với plaintext.
5. Có số đo sơ bộ và có căn cứ cho tham số; biết giới hạn của kết quả.
6. Có kế hoạch rõ ràng để biến thử nghiệm thành hệ thống đánh giá được ở đồ án tốt nghiệp.

**Mức prototype yêu cầu nội bộ:** script/notebook chạy trên một máy, tách các vai trò về logic. Có thể dùng dữ liệu giả lập của 2–3 ngân hàng trong cùng tiến trình. Chưa cần một web app hoàn chỉnh hoặc nhiều máy chủ độc lập.

### 4.2. Kế hoạch theo tuần

| Tuần                      | Công việc chính                                                                                                           | Sản phẩm cuối tuần và tiêu chí hoàn thành                                                             |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **W1: 27/10–01/11**       | Chốt workload; tạo 10–20 giao dịch mẫu; tính tay; liệt kê mục tiêu privacy; đưa các câu hỏi còn mở cho GVHD               | Đặc tả 1–2 trang, bảng đầu vào/đầu ra và danh sách quyết định; không còn mơ hồ “TPP sẽ tính gì”       |
| **W2: 02–08/11**          | Đọc sâu hai bài cốt; lập DFD và bảng TPP view; xác định phân bố khóa; cập nhật proposal ngắn theo phạm vi mới             | Hai phiếu đọc, literature matrix ngắn, threat model v1, quyết định về secret key/provisioning         |
| **W3: 09–15/11**          | Đọc tài liệu CKKS cần cho workload; thiết lập một thư viện; viết baseline plaintext; phác thảo hai cách biểu diễn         | Baseline cho cùng dữ liệu; sơ đồ biểu diễn; chạy được encrypt–decrypt và phép cộng bằng thư viện      |
| **W4: 16–22/11**          | Thử hai cách biểu diễn ở quy mô nhỏ; so sánh thao tác và thông tin lộ; chọn cấu hình ban đầu                              | Bảng so sánh, thiết kế đã chọn, cấu hình lưu được; cập nhật RQ và đóng góp theo bằng chứng literature |
| **W5: 23–29/11**          | Hoàn thiện script tổng chi tiêu và tổng theo loại; kiểm tra dữ liệu biên; kiểm tra không xuất secret key sang vai trò TPP | Bộ kiểm tra chức năng có kết quả plaintext/HE và tiêu chí sai số được ghi rõ                          |
| **W6: 30/11–06/12**       | Đo thử mã hóa, tính toán, giải mã và kích thước ciphertext; rà metadata; chạy lại từ cấu hình đã lưu                      | Bảng số đo sơ bộ, phiên bản môi trường, log thí nghiệm đã lọc; không gắn nhãn benchmark hệ thống      |
| **W7: 07–13/12**          | Hoàn thiện bản báo cáo đầu tiên; chuẩn bị slide; xin góp ý GVHD; nối từng RQ với kết quả hoặc việc còn thiếu              | Báo cáo v1 đầy đủ, slide nháp, danh sách sửa ưu tiên; demo chạy được theo script                      |
| **W8: 14–20/12**          | Sửa báo cáo; đóng băng code demo; tái chạy; diễn tập ít nhất một lần; chuẩn bị bản ghi dự phòng                           | Bộ nộp M3 hoàn chỉnh và checklist trước bảo vệ                                                        |
| **Dự phòng: 21/12–10/01** | Chỉnh theo lịch khoa/GVHD; sửa lỗi và diễn tập                                                                            | Bảo vệ chuyên ngành; lưu phản hồi thành backlog giai đoạn 2                                           |

Viết báo cáo tăng dần từ W1: phạm vi trước, related work khi đọc bài, thiết kế khi chốt, thực nghiệm khi có số liệu. Không dồn toàn bộ việc viết vào W7.

### 4.3. Bộ sản phẩm cuối giai đoạn 1

| Mã     | Sản phẩm để báo cáo     | Nội dung tối thiểu                                                                                                   |
| ------ | ----------------------- | -------------------------------------------------------------------------------------------------------------------- |
| **D1** | Báo cáo chuyên ngành    | Motivation, bài toán, related work có nguồn, RQ, thiết kế, threat model, thử nghiệm sơ bộ, giới hạn và kế hoạch tiếp |
| **D2** | Đặc tả dữ liệu/workload | Schema, loại dữ liệu, đơn vị, miền giá trị, phép tính và kết quả tham chiếu                                          |
| **D3** | Hồ sơ literature        | Khoảng 5–6 nguồn thiết yếu; hai bài đọc sâu; nguồn trực tiếp cho các nhận định quan trọng                            |
| **D4** | Hồ sơ thiết kế          | DFD, trust boundaries, bảng khóa, TPP view, thông tin lộ được chấp nhận và quyết định chọn biểu diễn                 |
| **D5** | Mã thử nghiệm CKKS      | Plaintext baseline + encode/encrypt/evaluate/decrypt + dữ liệu mẫu + hướng dẫn chạy                                  |
| **D6** | Kết quả sơ bộ           | Đúng/sai theo case, sai số, thời gian từng bước, dung lượng và cấu hình máy/thư viện                                 |
| **D7** | Bộ bảo vệ               | Slide, kịch bản demo, bản ghi demo dự phòng và câu trả lời cho các câu hỏi trọng tâm                                 |
| **D8** | Kế hoạch tốt nghiệp     | Phần kế thừa, phần cần tích hợp, thí nghiệm chính, rủi ro và mốc hoàn thành                                          |

Số trang, thời lượng trình bày và biểu mẫu nộp phải theo hướng dẫn của khoa/GVHD. Kế hoạch này xác định nội dung cần có, không thay thế quy định học phần.

### 4.4. Điều kiện qua mốc M3

- [ ] GRC, forecasting và credit scoring không còn xuất hiện như mục tiêu cần thực hiện.
- [ ] Workload chỉ có các thống kê đã chọn; biểu đồ được tạo ở client sau giải mã.
- [ ] Người giữ secret key và quyền của provisioning được mô tả nhất quán.
- [ ] Có danh sách metadata công khai và giới hạn bảo vệ.
- [ ] Script tính đúng theo tiêu chí đã ghi, với các case thường và case biên.
- [ ] Các đầu vào trùng type được mã hóa bằng các lần mã hóa độc lập; không dùng nhãn ciphertext cố định để thay type.
- [ ] Không gọi việc quan sát ciphertext khác nhau là chứng minh semantic security.
- [ ] Có số đo sơ bộ tái chạy được, kèm cấu hình.
- [ ] Mỗi nhận định về công trình khác có nguồn; suy luận gap được đánh dấu và giới hạn.
- [ ] Báo cáo, slide và demo đã được kiểm tra cùng nhau.

**Chưa cần ở giai đoạn 1:** provisioning service sản xuất, giao diện hoàn chỉnh, triển khai phân tán thật, benchmark mạng đầy đủ, chứng minh hình thức hoàn chỉnh hoặc bài báo được nhận.

## 5. Giai đoạn 2 — Đồ án tốt nghiệp

### 5.1. Phần phát triển thêm so với chuyên ngành

| Chuyên ngành đã có                         | Tốt nghiệp phải làm thêm                                                        |
| ------------------------------------------ | ------------------------------------------------------------------------------- |
| Thử nghiệm CKKS trên một máy               | Luồng Bank–TPP–Client và provisioning tách vai trò, truyền thông điệp thực      |
| Dữ liệu các ngân hàng giả lập trong script | Nhiều bank service/instance dùng cấu hình tương thích                           |
| Threat model cho thiết kế                  | Kiểm tra kiến trúc triển khai thực tế có giữ đúng các giả định và luồng dữ liệu |
| Số đo sơ bộ                                | Benchmark có baseline, kiểm soát biến, lặp và phân tích biến thiên              |
| Giả thuyết/đóng góp dự kiến                | Trả lời RQ bằng kết quả và giới hạn cụ thể                                      |
| Hướng dẫn chạy thử                         | Gói tái lập cho prototype và thực nghiệm                                        |

### 5.2. Kế hoạch theo chặng

| Thời gian       | Công việc                                                                                                             | Điều kiện hoàn thành                                                                              |
| --------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **11–24/01**    | Xử lý phản hồi chuyên ngành; chốt protocol/API, định dạng payload, key/context ID, phân bố khóa và cơ chế bảo vệ kênh | Thiết kế tích hợp có thông điệp mẫu; chọn thư viện và môi trường; backlog bắt buộc/không bắt buộc |
| **25–31/01**    | Dựng luồng một ngân hàng → TPP → client; client hiển thị kết quả đơn giản                                             | Chạy end-to-end được trên dữ liệu mẫu; không cần dashboard hoàn chỉnh                             |
| **01–14/02**    | Khoảng linh hoạt cho nghỉ, lịch học và phần bị trễ; tài liệu hóa hoặc xử lý lỗi nhỏ nếu có thời gian                  | Không đặt mốc trọng yếu phụ thuộc toàn bộ hai tuần này; điều chỉnh theo lịch thực tế              |
| **15–21/02**    | Tích hợp provisioning; kiểm tra cấp phát theo vai trò và cấu hình                                                     | M4: Bank lấy đúng public material; TPP lấy đúng evaluation material; client nhận đúng kết quả     |
| **22/02–07/03** | Mở rộng đa ngân hàng; kiểm tra sai key/context; kiểm tra payload/log/kết quả; hoàn thiện UI tối thiểu                 | Demo đa ngân hàng; bảng đối chiếu thiết kế với dữ liệu quan sát tại từng thành phần               |
| **08–21/03**    | Hoàn thiện baseline và công cụ đo; chạy pilot; chọn quy mô, số lần lặp, ngưỡng sai số, biến độc lập                   | M5: protocol thí nghiệm được ghi và đóng băng; từ đây không thêm tính năng nghiệp vụ              |
| **22/03–04/04** | Thí nghiệm chính đợt 1: baseline và bảo vệ amount/type; thu thập số liệu tài nguyên                                   | Có dữ liệu đo gốc và bản phân tích đầu tiên; xử lý lỗi đo trước khi mở rộng                       |
| **05–18/04**    | Thí nghiệm chính đợt 2: kích thước dữ liệu, số ngân hàng, số loại hoặc cấu hình CKKS đã chọn                          | Có kết quả cho các RQ; chỉ chạy thêm khi có câu hỏi hoặc kết quả bất thường cụ thể                |
| **19–25/04**    | Kiểm tra kết quả, hoàn tất phân tích; chốt limitations                                                                | M6: đóng băng dữ liệu thực nghiệm và kết luận chính                                               |
| **26/04–09/05** | Hoàn thiện luận văn, hình/bảng, threat model cuối; GVHD xem bản đầy đủ                                                | Báo cáo v1 hoàn chỉnh; mỗi kết luận trỏ được đến bằng chứng                                       |
| **10–23/05**    | Sửa theo góp ý; tái lập bản phát hành; slide, demo và diễn tập                                                        | M7: sẵn sàng nộp, bảo vệ                                                                          |
| **24/05–06/06** | Dự phòng; theo lịch nộp/bảo vệ chính thức                                                                             | Chỉ sửa lỗi, bổ sung giải thích và luyện trình bày                                                |

Nếu hạn nộp luận văn thực tế sớm hơn 23/05, phải kéo mốc M7 lên theo hạn đó và rút bớt thí nghiệm tùy chọn. Không chờ đến tháng 5 mới kiểm tra lịch nộp.

### 5.3. Phạm vi provisioning vừa đủ

**Bắt buộc sau khi chốt mô hình khóa:**

- Đăng ký và tra cứu public key, tham số và evaluation material theo đúng chủ sở hữu/phiên bản.
- Có cơ chế xác thực, phân quyền phù hợp với môi trường prototype.
- Ngăn gửi nhầm secret material cho TPP; kiểm tra nội dung được serialize.
- Ràng buộc job và ciphertext với key/context đang dùng; từ chối trường hợp không tương thích.
- Có cách ghi nhận trạng thái phiên bản đủ để tái lập thí nghiệm.

**Chưa đưa thành nhánh nghiên cứu riêng:** HSM, phục hồi khóa đa thiết bị, threshold custody, enterprise rotation, nhiều KMS provider, high availability.

Tính năng cụ thể của sản phẩm KMS phải được kiểm tra trước khi chọn. Nếu không phù hợp với định dạng khóa HE, có thể dùng provisioning service cho public/evaluation material theo thiết kế đã duyệt; không mặc định một API KMS thương mại thực hiện được mọi thao tác CKKS.

### 5.4. Đánh giá chức năng và bảo mật triển khai

| Câu hỏi                                                     | Bằng chứng dự kiến                                                                                                   |
| ----------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Các tổng sau giải mã có khớp baseline trong ngưỡng đã chọn? | Bộ kiểm tra với dữ liệu thường, tất cả cùng loại, không có giao dịch, số lượng vượt một batch và giá trị biên hợp lệ |
| TPP có nhận khóa hoặc plaintext không được phép?            | Kiểm tra serialization, payload, log, cấu hình và đường trả kết quả                                                  |
| Type có bị lộ qua nhãn/nhóm/request?                        | So sánh schema, batch layout, endpoint và metadata với mục tiêu bảo vệ                                               |
| Client có gửi kết quả giải mã trở lại TPP?                  | Kiểm tra API/UI/telemetry của prototype                                                                              |
| Nhiều ngân hàng có dùng đúng key/context?                   | Case đúng; case sai key ID, sai phiên bản hoặc tham số; hành vi từ chối được ghi                                     |
| Provisioning có phân phối đúng quyền?                       | Kiểm tra truy cập theo vai trò và nội dung khóa nhận được                                                            |
| Tính đúng đắn chức năng có tái lập?                         | Dữ liệu/seed, cấu hình, lệnh chạy và kết quả lưu được                                                                |

Các kiểm tra truy cập, context và định dạng là kiểm tra triển khai. Chúng không biến threat model chính thành TPP malicious và không chứng minh evaluator thực thi đúng trước đối thủ cố ý gian lận.

### 5.5. Thiết kế benchmark

Ba cấu hình nền:

1. **P0:** plaintext trong môi trường thử nghiệm.
2. **P1:** CKKS bảo vệ amount, type công khai.
3. **P2:** CKKS bảo vệ amount và type theo thiết kế mục tiêu.

Đây là các mốc đối chiếu về thiết kế, không phải ba sản phẩm hoàn chỉnh. Cả ba sử dụng cùng dữ liệu đầu vào, cùng định nghĩa thống kê và cùng điều kiện tài nguyên/kênh truyền. Ghi rõ mọi khác biệt về tiền xử lý hoặc lượng công việc ở ngân hàng.

**Biến chính:** số giao dịch.  
**Biến bổ sung phù hợp bối cảnh:** số ngân hàng; giữ tổng dữ liệu cố định trong một nhóm thí nghiệm, giữ dữ liệu mỗi ngân hàng cố định trong nhóm khác.  
**Biến tùy chọn:** số loại chi tiêu hoặc một số cấu hình CKKS hợp lệ. Không chạy toàn bộ tích Descartes của mọi tham số.

**Chỉ số cần báo cáo:**

- Sai số tuyệt đối và sai số tương đối có xử lý giá trị gần 0.
- Độ trễ toàn luồng và thời gian mã hóa, serialize, truyền, evaluate, deserialize, giải mã.
- Thời gian thiết lập khóa và dung lượng evaluation keys báo cáo riêng.
- Bộ nhớ đỉnh và byte truyền; CPU nếu công cụ đo đủ tin cậy.
- Phân bố thời gian qua các lần chạy; số lần lặp do pilot quyết định.
- Cấu hình an toàn, phần cứng, thư viện, phiên bản và giới hạn workload.

Không cộng thời gian các bank chạy song song thành độ trễ người dùng. Phân biệt mô phỏng mạng trên một máy với kết quả trên nhiều máy; chỉ kết luận theo môi trường đã đo.

### 5.6. Bộ sản phẩm cuối giai đoạn 2

- [ ] Luận văn hoàn chỉnh theo biểu mẫu của khoa, có nguồn cho các nhận định.
- [ ] Prototype chạy được luồng đa ngân hàng, TPP, client và provisioning.
- [ ] Client hiển thị tổng chi tiêu và biểu đồ theo loại từ kết quả đã giải mã.
- [ ] Threat model và tài liệu phân bố khóa khớp với mã triển khai.
- [ ] Bộ kiểm tra chức năng và kiểm soát triển khai.
- [ ] Kết quả benchmark có dữ liệu đo gốc, script phân tích và cấu hình.
- [ ] Phân tích thông tin còn lộ và giới hạn của các kết luận bảo mật.
- [ ] Hướng dẫn tái chạy; mã nguồn được gắn phiên bản phát hành.
- [ ] Slide, demo trực tiếp, video dự phòng và câu hỏi–trả lời.
- [ ] Bảng chỉ rõ đóng góp cá nhân nếu thực hiện cùng người khác.

**Mức đạt đề xuất:** hoàn thành workload và các kiểm tra đã định nghĩa; có bằng chứng đủ để trả lời RQ ngay cả khi một số cấu hình HE không đạt hiệu năng mong muốn. Không đặt điều kiện “phải nhanh” hoặc “phải có paper” để coi đồ án hoàn thành.

## 6. Chuỗi nghiên cứu cần giữ xuyên suốt

| RQ dự kiến để hoàn thiện ở giai đoạn 1                                                   | Giai đoạn 1 cung cấp           | Giai đoạn 2 hoàn tất                                 |
| ---------------------------------------------------------------------------------------- | ------------------------------ | ---------------------------------------------------- |
| RQ1: Biểu diễn và xử lý dữ liệu thế nào để bảo vệ amount/type dưới các giả định đã chọn? | Thiết kế, threat model, script | Luồng tích hợp và kiểm tra việc triển khai           |
| RQ2: Thông tin nào còn lộ qua metadata và tổ chức dữ liệu?                               | TPP view và phân tích schema   | Kiểm tra luồng thực tế, so sánh các cấu hình         |
| RQ3: Chi phí và sai số bổ sung của thiết kế là bao nhiêu?                                | Pilot đơn máy                  | Benchmark toàn luồng, quy mô dữ liệu và đa ngân hàng |

Đây là RQ dự kiến được chuyển từ phạm vi đã bàn, cần tinh chỉnh sau đọc sâu. Không dùng “chưa ai làm” như research gap nếu chưa có bằng chứng. Chỉ rõ khác biệt ứng dụng/đánh giá so với các công trình được đối chiếu.

## 7. Cách chia thời gian mỗi tuần

**Dự toán cho riêng Đạt:**

| Giai đoạn          | Ngân sách đề xuất                           | Cách phân bổ                                                                 |
| ------------------ | ------------------------------------------- | ---------------------------------------------------------------------------- |
| Giai đoạn 1        | Khoảng 12–15 giờ/tuần                       | 3 buổi tập trung × 3 giờ; 2–3 giờ đọc/viết; khoảng 1 giờ rà soát và cập nhật |
| Giai đoạn 2        | Khoảng 15–18 giờ trong tuần làm việc đầy đủ | 4 buổi tập trung × 3 giờ; phần còn lại dành cho đọc, phân tích và viết       |
| Tuần trước báo cáo | Giữ ngân sách nhưng đổi trọng tâm           | Sửa báo cáo, diễn tập và kiểm tra demo; hạn chế viết tính năng mới           |

Đây là mức thử để lập kế hoạch. Sau hai tuần đầu, so thời gian thực tế với dự toán. Nếu không duy trì được, giảm phần tùy chọn hoặc giãn công việc theo lịch khoa; không bù bằng cách dồn code vào tuần bảo vệ.

Mỗi tuần chỉ đặt **một sản phẩm chính** và tối đa hai sản phẩm phụ. Cập nhật bốn dòng: đã hoàn thành gì, bằng chứng ở đâu, đang mắc gì, tuần sau bàn giao gì.

Nếu Phú tiếp tục cùng làm sau khi bỏ GRC, cần phân công lại theo khả năng và yêu cầu đánh giá cá nhân. Phương án để thảo luận: Đạt phụ trách threat model/thiết kế CKKS/lập luận; người cùng nhóm phụ trách tích hợp/provisioning/công cụ đo; hai bên cùng review. Kế hoạch không mặc định Phú đã nhận phần việc này hoặc dùng nhân lực của Phú để bảo đảm các hạn trên.

## 8. Kế hoạch rút gọn khi bị chậm

| Tình huống                         | Hành động                                                                                                |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------- |
| Đến 15/11 còn mơ hồ dữ liệu/type   | Chốt danh mục loại cố định và dữ liệu đã gán loại; không thêm bài toán phân loại                         |
| Đến 22/11 chưa chọn được biểu diễn | Chọn một phương án chạy được với mục tiêu privacy đã nêu; phương án còn lại chỉ đối chiếu thiết kế       |
| Đến 06/12 thử nghiệm chưa ổn       | Giảm dữ liệu, số loại và mức tối ưu; giữ tổng chi tiêu + tổng theo loại và viết rõ giới hạn              |
| Đến 21/02 tích hợp chậm            | Ưu tiên dịch vụ tối thiểu và provisioning đủ dùng; cắt dashboard nâng cao và lựa chọn triển khai thứ hai |
| Đến 21/03 chưa có pipeline đo      | Dừng thêm chức năng; hoàn thiện P0/P1/P2 và công cụ đo trước khi mở rộng quy mô                          |
| Đến 25/04 thiếu một phần kết quả   | Bỏ biến tùy chọn; báo cáo phạm vi đã đo; giữ thời gian viết tháng 5                                      |

**Thứ tự cắt khi thiếu thời gian:** giao diện đẹp → biến thể padding nâng cao → nhiều thư viện/cấu hình → benchmark phần cứng bổ sung → tối ưu sâu.

**Không cắt:** đặc tả mục tiêu bảo vệ, phân bố khóa, đúng đắn phép tính, baseline phù hợp, mô tả tham số, nguồn trích dẫn và báo cáo giới hạn.

Không thay đổi threat model hoặc làm lộ type để dễ triển khai mà vẫn giữ nguyên tuyên bố bảo mật. Nếu mục tiêu không thực hiện được, cần báo GVHD và điều chỉnh công khai.

## 9. Việc làm ngay: 27/10–01/11/2026

| Buổi                       | Công việc                                                                             | Bàn giao                                        |
| -------------------------- | ------------------------------------------------------------------------------------- | ----------------------------------------------- |
| **Buổi 1 — khoảng 2 giờ**  | Viết phạm vi một trang: mục tiêu, workload, người nhận kết quả, những gì đã bỏ        | Scope v1 và các điểm cần quyết định             |
| **Buổi 2 — khoảng 2 giờ**  | Tạo 10–20 giao dịch, ít nhất ba loại; tính tay các tổng; thêm một số đầu vào lặp      | Dữ liệu mẫu + kết quả tham chiếu                |
| **Buổi 3 — khoảng 3 giờ**  | Vẽ DFD bản mới có Bank, TPP, Client, Provisioning; lập bảng plaintext/ciphertext/khóa | DFD v1 và bảng TPP view                         |
| **Buổi 4 — khoảng 3 giờ**  | Đọc sơ nguồn, chọn hai bài cốt cho W2; lập phiếu đọc; ghi câu hỏi cho GVHD            | Danh sách nguồn ngắn và kế hoạch đọc            |
| **Rà soát — khoảng 1 giờ** | Kiểm tra còn quyết định nào chặn W2; xác nhận cách báo cáo hai học phần với GVHD      | Cập nhật tiến độ và danh sách điều cần xác nhận |

**Những điểm nên xác nhận sớm với GVHD:** ngày nộp/bảo vệ thực tế, mẫu báo cáo, sản phẩm tối thiểu chuyên ngành, cách kế thừa sang tốt nghiệp và đánh giá đóng góp cá nhân. Có thể tiếp tục các việc độc lập trong lúc chờ trả lời.

## 10. Cách trình bày trước hội đồng chuyên ngành

Cấu trúc nội dung đề xuất, điều chỉnh theo thời lượng thực tế:

1. Bài toán: TPP thống kê lịch sử giao dịch nhưng không được đọc amount/type.
2. Mô hình: các bên, khóa, người giải mã và thông tin công khai.
3. Công trình liên quan: kế thừa gì, khác biệt được khảo sát là gì.
4. Thiết kế CKKS: biểu diễn dữ liệu và phép tính tương ứng.
5. Demo: đầu vào mẫu → ciphertext tại TPP → kết quả client.
6. Kết quả sơ bộ: đúng đắn, sai số và chi phí đã đo.
7. Giới hạn và kế hoạch tốt nghiệp.

Các câu hỏi cần tự trả lời trước bảo vệ:

- Vì sao chọn CKKS cho workload này, và đã cân nhắc lựa chọn khác ở mức nào?
- Nếu không có khóa bí mật, TPP tính tổng theo loại bằng cách nào?
- Ciphertext khác nhau đã đủ kết luận bảo mật chưa?
- Dữ liệu nào vẫn công khai, và kết luận privacy giới hạn ra sao?
- KMS/provisioning có thể giải mã không?
- Đồ án chuyên ngành đã tạo được bằng chứng gì; tốt nghiệp sẽ bổ sung điều gì?

## 11. Nguồn kỹ thuật dùng để định hướng công việc

Các mốc, giờ làm việc và tiêu chí bàn giao ở trên là đề xuất của kế hoạch. Các nguồn dưới đây phục vụ kiểm tra những giả định kỹ thuật, không xác nhận tính mới của đề tài.

[^ckks]: Cheon, Kim, Kim, Song, **Homomorphic Encryption for Arithmetic of Approximate Numbers**, ASIACRYPT 2017. [ePrint 2016/421](https://eprint.iacr.org/2016/421). Cơ sở cho số học gần đúng, rescaling và batching của CKKS; dùng khi giải thích cách biểu diễn và sai số.

[^params]: **Security Guidelines for Implementing Homomorphic Encryption**, IACR Communications in Cryptology. [Nguồn](https://cic.iacr.org/p/1/4/26). Hướng dẫn tham số gắn với an toàn, tính đúng đắn và hiệu năng; dùng khi lựa chọn và ghi cấu hình.

[^security]: Microsoft SEAL, **SECURITY.md**, phần “Correct Use of Microsoft SEAL” và “Ciphertext Authenticity”. [Nguồn chính thức](https://github.com/microsoft/SEAL/blob/main/SECURITY.md). Dùng khi phân tích đường giải mã, đầu ra phụ thuộc khóa và giới hạn của ciphertext authentication; không coi test chức năng là chứng minh an toàn.

Khi thực hiện W3–W4, đối chiếu thuật toán với [^ckks] và tham số với [^params]. Khi hoàn thiện luồng kết quả và kiểm tra triển khai ở giai đoạn 2, đối chiếu các cảnh báo liên quan trong [^security]. Ghi phiên bản thư viện và nguồn tài liệu dùng trong báo cáo.
