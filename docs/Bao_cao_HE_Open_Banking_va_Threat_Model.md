# Bảo vệ dữ liệu giao dịch trong phân tích thuê ngoài trên Open Banking đa ngân hàng bằng mã hóa đồng cấu

**Báo cáo tiến độ đồ án chuyên ngành · Nguyễn Tấn Đạt · 08/11/2026**

## Tóm tắt

Đồ án nghiên cứu cách hai ngân hàng cung cấp dữ liệu để một nhà cung cấp dịch vụ bên thứ ba (TPP) lập báo cáo dòng tiền cho cùng một khách hàng. Mục tiêu là cho TPP tính tổng theo nhóm và chiều giao dịch mà không nhận số tiền, nhóm, chiều hay kết quả ở dạng rõ. Trong kiến trúc đề xuất, hai ngân hàng mã hóa bằng cùng khóa công khai của khách hàng, TPP tính trên bản mã và chỉ client giải mã. Trên 200 giao dịch giả lập, thử nghiệm CKKS trong một tiến trình đã tính được 16 tổng tiền; ở cấu hình scaling 50 bit, sai số tuyệt đối lớn nhất qua ba lượt chạy toàn bộ dữ liệu là 0,00347 VND.[^exp] Đây là bằng chứng chức năng cho phép tổng hợp, chưa xác nhận tính bí mật của một triển khai phân tán.

## 1. Động cơ, vấn đề và đóng góp

API thông tin tài khoản có thể cung cấp lịch sử giao dịch, trong đó chiều ghi có/ghi nợ và mã nghiệp vụ là các thuộc tính khác nhau. Đặc tả giao dịch của Open Banking UK là nguồn tham chiếu cho cách phân biệt này.[^ob] Trong kịch bản đồ án, một ngân hàng chỉ có lịch sử của chính nó; khách hàng muốn xem phân bố dòng tiền trên các ngân hàng đã chọn. Nếu TPP nhận các dòng giao dịch rõ để lập báo cáo thì nó cũng đọc được từng dòng, kể cả khi đường truyền đã mã hóa. Mã hóa đồng cấu (HE) cho phép chuyển phép tính sang miền bản mã; CKKS hỗ trợ số học gần đúng.[^ckks]

**Vấn đề nghiên cứu:** làm thế nào tổ chức dữ liệu, khóa và phép tính để TPP lập được báo cáo mà những gì nó quan sát không tiết lộ thêm các trường phải giấu? **Đóng góp đang thực hiện** là thiết kế luồng đa ngân hàng, đặc tả thông tin được phép lộ và đánh giá cách dùng HE trên một khối lượng công việc tái lập. Nhóm không đề xuất hệ mật mới hoặc công thức tài chính mới. Chưa có căn cứ từ việc đối chiếu sâu các công trình để khẳng định đây là ứng dụng đầu tiên của HE trong Open Banking.

Các câu hỏi dưới đây diễn đạt lại mục tiêu thiết kế và đánh giá; chúng chưa phải kết luận nghiên cứu:

1. Với cùng một bộ khóa của khách hàng, dữ liệu và metadata nào phải qua từng ranh giới, và TPP có thể quan sát được gì?
2. Có thể tính đúng các tổng theo nhóm và chiều trong sai số thực nghiệm đã đặt, với thời gian và dung lượng bản mã bao nhiêu?
3. Khi tạo và xem lại báo cáo, thiết kế có làm lộ thuộc tính được bảo vệ qua cấu trúc gói tin, lưu trữ hoặc phản hồi từ client không?

### 1.1. Định vị bài toán bằng hai đối chứng

**Bối cảnh ngân hàng.** Luồng đang xét là *đọc thông tin tài khoản*: ngân hàng đã ghi nhận giao dịch, khách hàng yêu cầu một báo cáo hồi cứu. Nó không phát lệnh chuyển tiền, quyết định cho vay hay dự báo thu nhập. Phụ lục kỹ thuật Việt Nam liệt kê API lấy lịch sử giao dịch trong nhóm AIS; đặc tả Anh cũng có tài nguyên Transactions.[^vn][^ob] Hai tài liệu xác lập tính thực tế của **đầu vào**. Việc ngân hàng biến đầu vào đó thành vector HE *trước khi gửi* là thay đổi kiến trúc do nhóm đề xuất; nhóm chưa triển khai một endpoint ngân hàng đạt chuẩn.

**Đối chứng hệ thống phân tán.** FAMHE cho các nhà cung cấp dữ liệu tính cục bộ rồi tổng hợp các kết quả mã hóa bằng khóa tập thể; kết quả có thể được chuyển về khóa người truy vấn. Đó là công trình phân tích dữ liệu y sinh, không phải triển khai Open Banking.[^famhe] Nó cho thấy hai quyết định phải biện minh riêng: **tính phần nào ở nguồn** và **ai được giải mã**. Đối với báo cáo cố định của đồ án, ngân hàng hoàn toàn có thể phân nhóm và cộng trước. Vì vậy câu hỏi có thể bảo vệ là “khi giao phép phân nhóm và tổng hợp bản mã cho TPP, thiết kế bảo vệ thuộc tính nào và phải trả chi phí bao nhiêu?”, không phải “để tính các tổng này bắt buộc phải có FHE”. Hai nguồn tham chiếu này không đủ để kết luận về khoảng trống của toàn bộ văn liệu.

## 2. Phạm vi, tác nhân và khóa

Các vai trò, quyền thấy dữ liệu và giả định trong bảng là **quyết định thiết kế** của đồ án, không phải yêu cầu của một chuẩn ngân hàng.[^dfd]

| Tác nhân | Trách nhiệm trong thiết kế | Dữ liệu/khóa |
|---|---|---|
| Client của khách hàng | Yêu cầu cấp khóa cho thiết bị, xác minh và mở gói, chọn ngân hàng/kỳ, giải mã và hiển thị | Giữ bí mật mở gói và lưu SK của CKKS ở D2; không tự sinh bộ khóa CKKS |
| Ngân hàng A/B | Lọc giao dịch theo kỳ, gán nhóm, đóng gói và mã hóa trước khi gửi | Mỗi ngân hàng thấy dữ liệu rõ của chính mình; cả hai nhận cùng PK và ngữ cảnh HE |
| Enclave của provisioning server | Kiểm tra yêu cầu; dùng OpenFHE sinh bộ khóa từng khách hàng và bọc SK cho thiết bị đã xác thực | Thấy SK rõ trong lúc sinh/bọc; không cung cấp API trả SK rõ hoặc giải mã báo cáo |
| Dịch vụ điều phối của provisioning server (host) | Chuyển gói có thể kiểm chứng đến đúng vai trò | Thấy PK/EK, ngữ cảnh và gói SK đã bọc; không được có SK rõ hay bí mật mở gói |
| TPP | Yêu cầu dữ liệu, tính báo cáo trên bản mã, lưu bản mã kết quả để xem lại | Nhận EK và ngữ cảnh HE; không cần được cấp PK hoặc SK. Biết ngân hàng, kỳ, số bản ghi và từ điển nhóm |

**Giả định:** ngân hàng xử lý đúng; client đáng tin; mã enclave, cơ chế cách ly và việc xác thực thiết bị đáng tin; bên nhận kiểm tra nguồn và liên kết của gói thay vì tin riêng host; kênh liên lạc có xác thực và được bảo vệ. Hai ngân hàng dùng chung PK của *một khách hàng*, không dùng khóa chung cho mọi khách hàng. Đề tài tập trung vào bảo vệ dữ liệu khi TPP xử lý; khía cạnh hậu lượng tử nằm ở việc khảo sát HE dựa trên lattice. Không suy ra mức an toàn lượng tử đầu cuối từ việc dùng CKKS. Việc triển khai trao đổi khóa hậu lượng tử, chữ ký, OAuth/JWT, đánh giá tuân thủ và HE đa khóa nằm ngoài phạm vi hiện tại.[^ckks][^exp]

### 2.1. Vì sao đặt khóa và phép giải mã ở những vị trí này?

Yêu cầu nghiệp vụ đã chọn là **chỉ khách hàng đọc báo cáo đa ngân hàng**. Nếu cấp SK cho TPP để dựng biểu đồ phía server thì chính bên cần được giới hạn lại có phương tiện giải mã các đầu vào nhận được. Đặt SK trên client cho phép TPP trả nguyên bản mã; chi phí là client phải giữ được khóa tương ứng để đọc lại báo cáo cũ. D1 có bản mã còn hạn không đồng nghĩa khách hàng có thể khôi phục SK đã mất. Đồ án không đưa ra cơ chế khôi phục khóa.[^dfd]

Hai ngân hàng của cùng khách hàng nhận cùng PK và ngữ cảnh, nên phép cộng giữa chúng trong prototype dùng một hệ khóa. Phương án mỗi ngân hàng giữ khóa riêng sẽ đặt thêm bài toán phối hợp khóa/giải mã; FAMHE là ví dụ về **một** cách giải bài toán khác đó, không phải bằng chứng rằng ngân hàng cần một bên phân phối khóa.[^exp][^famhe] Nhóm giao việc sinh và cấp bộ khóa cho enclave của provisioning server để client chỉ cần nhận SK đúng thiết bị. Đổi lại, enclave trở thành nơi thứ hai từng thấy SK rõ; ngân hàng phải xác minh liên kết khách hàng–PK từ nguồn cấp tin cậy, và enclave phải xác minh khóa nhận trước khi bọc SK. Nếu ràng buộc sai, một ciphertext có thể hoàn toàn hợp lệ nhưng sai người nhận. Đây là lý do T5 ở mục 6 phải tồn tại, ngay cả khi thuật toán mã hóa đúng.[^dfd]

Lưu **kết quả** tại D1 có một mục đích cụ thể: khách hàng xem lại được đúng báo cáo cũ mà TPP không phải gọi A/B và tính lại. Lưu luôn đầu vào không tạo thêm lợi ích cho thao tác đó nên bị loại khỏi D1. Đánh đổi là dữ liệu phục vụ tìm báo cáo, kiểm tra quyền và hạn dùng vẫn hiện diện. Phân tích người chỉ có bản sao D1 phải dựa trên đúng những trường này, không được đồng nhất “kho chỉ chứa kết quả mã hóa” với “kho không tiết lộ thông tin nào”.[^dfd]

## 3. Dữ liệu, báo cáo và đáp án tham chiếu

### 3.1. Từ bản ghi ngân hàng đến bộ tám nhóm: căn cứ và giới hạn

Một bút toán có thể trả lời ba câu hỏi khác nhau: **tiền đi vào hay đi ra** (chiều), **ngân hàng đã hạch toán nghiệp vụ gì** (loại nghiệp vụ), và **khách hàng dùng tiền vào mục đích gì** (mục đích kinh tế). Ví dụ, “chuyển ra 5 triệu” chỉ trả lời chắc hai ý đầu nếu nguồn có mã chuyển khoản; bản thân số tiền và chiều không chứng minh đó là trả nợ, tiền thuê nhà hay chi tiêu cá nhân. Nhóm chọn phân loại theo **nghiệp vụ có bằng chứng tại nguồn**. Đây là lựa chọn thiết kế nhằm không đưa một bộ suy đoán hành vi khách hàng vào trước bước mã hóa.

| Nguồn đối chiếu | Đọc ở đâu và thấy gì? | Hệ quả đối với thiết kế |
|---|---|---|
| Việt Nam — đặc tả Open API | Phụ lục 01, mục 3.7, bảng dữ liệu trả về của lịch sử giao dịch: có số tiền, chỉ báo credit/debit và thông tin bổ sung; bảng này không liệt kê một enum tám loại như bảng của đồ án.[^vn] | Không giả định TPP có thể lấy tám nhóm từ một API Việt Nam bất kỳ. Ngân hàng mô phỏng đóng vai trò nguồn có nhãn; độ bao phủ ánh xạ trong dữ liệu thật chưa đo. |
| Anh — Open Banking UK | Trong Transactions, tra đúng đường dẫn cấp giao dịch của `CreditDebitIndicator`, `BankTransactionCode`, `ProprietaryBankTransactionCode` và `MerchantDetails/MerchantCategoryCode`. Mã giao dịch và mã ngành của người bán là hai trường khác nhau.[^ob] | Giữ chiều độc lập với loại nghiệp vụ; không biến mã ngành người bán thành thuộc tính bắt buộc cho mọi giao dịch. |
| Úc — Consumer Data Standards | `BankingTransactionV2 → Enumerated Values → type` nêu phí, lãi trả/thu, chuyển đến/đi, thanh toán, ghi nợ trực tiếp và loại khác.[^au] | Có căn cứ trực tiếp để giữ nhóm chuyển khoản, thanh toán, lãi, phí và loại khác. Các nhãn của Úc không phải danh mục mà mọi ngân hàng Việt Nam buộc dùng. |
| ISO 20022 — Bank Transaction Codes | Danh mục có họ/họ con theo nghiệp vụ, trong đó phân biệt tiền mặt, khoản vay, tiền gửi kỳ hạn và lãi. Westpac còn công bố bảng ánh xạ mã sao kê nội bộ sang mã ISO, ví dụ phí.[^btc][^west] | ISO là từ vựng để đối chiếu ngữ nghĩa. Bảng của Westpac là một ví dụ triển khai sao kê, không chứng minh mọi API trả cùng mã hay cùng độ chi tiết. |

### 3.2. Quyết định theo từng nhóm

Bốn tiêu chí nhóm dùng để rút gọn: có nghiệp vụ nhận diện được từ nguồn; có ý nghĩa khi đọc dòng tiền; có quy tắc tránh tính một dòng hai lần; và có thể giữ cùng một danh sách cột ở cả hai ngân hàng. **Số tám không phải kết quả tối ưu hóa hay con số do tiêu chuẩn quy định.** Bảy nhóm có nghĩa cụ thể và một nhóm dự phòng đủ để kiểm tra mục tiêu hiện tại: TPP biết các nhóm có thể có mà không biết nhóm nào thực sự xuất hiện. Bảng sau phân biệt ví dụ từ tiêu chuẩn với quyết định ánh xạ của nhóm.[^data][^dfd]

| Nhóm giữ lại | Bằng chứng nghiệp vụ tại nguồn | Quyết định, lý do và trường hợp biên |
|---|---|---|
| TRANSFER | Úc phân biệt `TRANSFER_INCOMING` và `TRANSFER_OUTGOING`.[^au] | Gộp thành TRANSFER vì chiều đã có trường riêng. Chuyển khoản thông thường vẫn được tính; không suy ra mục đích chỉ từ nội dung chuyển tiền. |
| PAYMENT | Úc có loại `PAYMENT`, tách khỏi các loại chuyển khoản.[^au] | Giữ khi nguồn nhận diện là thanh toán. Không gán mọi giao dịch OUT thành PAYMENT: rút tiền và trả gốc đều có thể làm giảm tài khoản nhưng mang nghĩa khác. |
| CASH | ISO mô tả rút tiền `CWDL` và nộp tiền `CDPT` trong các họ nghiệp vụ liên quan.[^btc] | Theo dõi tiền rời hoặc nhập tài khoản qua tiền mặt. Rút ATM là CASH/OUT, không nói được tiền sau đó mua thứ gì; nộp tiền là CASH/IN, không mặc định là thu nhập. |
| LOAN_PRINCIPAL | ISO phân biệt giải ngân `DDWN` và thanh toán gốc `PPAY` trong nhóm khoản vay.[^btc] | Giữ gốc riêng để dòng tiền tài trợ không bị diễn giải như tiền lãi hay mua hàng. Chỉ dùng khi nhận diện được phần gốc. Khoản trả góp gộp gốc+lãi chưa tách không được đưa toàn bộ vào đây. |
| TERM_DEPOSIT_PRINCIPAL | ISO có họ Fixed Term Deposits (`FTDP`), với nghiệp vụ mở/gửi và hoàn trả tiền gửi; lãi có mô tả riêng.[^btc] | Theo góc nhìn tài khoản thanh toán, chuyển gốc sang tiền gửi kỳ hạn là OUT; hoàn gốc về là IN. Nhãn PRINCIPAL là giới hạn chủ động của nhóm: mã xác nhận đáo hạn chưa đủ nếu số tiền chứa cả lãi. |
| INTEREST | Úc có `INTEREST_PAID` và `INTEREST_CHARGED`.[^au] | Gộp vào một nhóm và giữ chiều theo bút toán. Giữ riêng vì 5 triệu hoàn gốc và 5 triệu lãi có cùng số tiền nhưng khác ý nghĩa. |
| FEE | Úc có `FEE`; bảng Westpac có dòng Fee, mã nội bộ 015, tương ứng `CAMT/ACCB/CHRG`.[^au][^west] | Phí do ngân hàng hạch toán riêng thuộc FEE, không mặc định là PAYMENT. Chỉ tính đúng khoản phí nhận diện được, không tự bóc phí khỏi một giá trị thanh toán tổng. |
| OTHER | Úc có loại `OTHER`.[^au] | Dùng khi có giao dịch hợp lệ nhưng thiếu căn cứ gán vào bảy nhóm trên. Nhờ đó tổng theo nhóm vẫn bảo toàn tổng sổ; tỷ lệ OTHER trên dữ liệu thật sẽ quyết định mức hữu dụng của biểu đồ. |

**Vì sao không có “ăn uống”, “lương”, “thu nhập” hoặc một cột DIRECT_DEBIT riêng?** MCC mô tả loại người bán và có thể không có ngay cả với giao dịch thanh toán; nó không phải bằng chứng cho mục đích của mọi bút toán.[^ob][^au] ISO thực sự có mã lương `SALA`; loại SALARY bị bỏ khỏi v1 vì phân tích mục đích thu nhập không phải câu hỏi đã chọn, chứ không phải ngân hàng không thể có dữ liệu lương.[^btc] DIRECT_DEBIT có trong danh mục Úc, nhưng cách thu tiền tự động chưa cho biết đó là thanh toán dịch vụ hay trả một nghĩa vụ khác. V1 không cần cột cho phương thức thu tiền; nếu không đủ ngữ nghĩa để phân loại thì để OTHER. Các loại bị loại không được ngầm cộng hết vào PAYMENT.

**Ví dụ ánh xạ trước khi mã hóa.** Giả sử A hạch toán 2.000.000 VND hoàn gốc vay với chỉ báo debit: A gán LOAN_PRINCIPAL/OUT. B ghi nhận một khoản chi cùng số tiền, cùng chiều, nhưng chỉ xác định là chuyển khoản: B gán TRANSFER/OUT. Nếu B biết đây là khoản trả nợ gộp cả gốc và lãi nhưng không tách được, B gán OTHER/OUT. Tổng tiền ra vẫn đúng trong cả ba trường hợp. Sai ở bước phân nhóm sẽ làm sai cơ cấu biểu đồ dù giải mã cho kết quả hoàn toàn khớp với dữ liệu đã nhập. Vì vậy bộ dữ liệu giả hiện kiểm được phép tính và cách che nhãn, **chưa kiểm được chất lượng phân loại của ngân hàng thật**.[^data][^exp]

### 3.3. Bộ dữ liệu và kết quả tham chiếu

Đơn vị là VND; số tiền đầu vào không âm. IN và OUT lần lượt là tiền vào và tiền ra **so với tài khoản được báo cáo**. Chúng là hai chiều, không phải hai nhóm giao dịch. Mỗi dòng có đúng một trong bảy nhóm cụ thể hoặc OTHER. Bảng dưới vừa định nghĩa bộ nhãn thử nghiệm vừa trình bày đáp án bản rõ của bộ 200 giao dịch giả lập; phân bố mẫu không đại diện khách hàng thực.[^data]

| Nhóm | Ý nghĩa | Số dòng | Tiền vào (VND) | Tiền ra (VND) |
|---|---|---:|---:|---:|
| TRANSFER | Chuyển khoản | 72 | 118.150.000 | 59.300.000 |
| PAYMENT | Thanh toán | 47 | 0 | 33.750.000 |
| CASH | Nộp/rút tiền mặt | 13 | 6.000.000 | 14.500.000 |
| LOAN_PRINCIPAL | Gốc khoản vay | 14 | 49.000.000 | 46.000.000 |
| TERM_DEPOSIT_PRINCIPAL | Gốc tiền gửi kỳ hạn | 10 | 32.000.000 | 30.000.000 |
| INTEREST | Tiền lãi | 17 | 530.000 | 1.460.000 |
| FEE | Phí | 14 | 0 | 280.000 |
| OTHER | Khác hoặc chưa đủ thông tin | 13 | 4.100.000 | 1.500.000 |

**Kiểm tra tổng:** ngân hàng A có 70 dòng; B có 130 dòng. Cộng hai ngân hàng được **209.780.000 VND vào**, **186.790.000 VND ra**; chênh lệch **22.990.000 VND**.[^data] Không đối soát chuyển khoản giữa các tài khoản cùng chủ. Vì vậy không diễn giải tổng vào là thu nhập, tổng ra là chi phí tiêu dùng, hoặc chênh lệch là số dư cuối kỳ. Bộ nhãn là quy ước của prototype: ưu tiên nhóm nghiệp vụ cụ thể; nếu nguồn không tách gốc và lãi thì không tự ước lượng phần gốc.

Với kỳ đã chọn, nhóm $k$ và chiều $d$, gọi $a_i$ là số tiền và $m_{i,k,d}$ là chỉ báo giao dịch $i$ thuộc đúng nhóm và chiều đó. Báo cáo mục tiêu có **16 tổng tiền** $S_{k,d}=\sum_i a_i m_{i,k,d}$ và **16 số đếm** $N_{k,d}=\sum_i m_{i,k,d}$. Tổng chạy qua các dòng của tất cả ngân hàng đã chọn. Sau giải mã, client tính trung bình mỗi giao dịch bằng $S_{k,d}/N_{k,d}$ và tỷ trọng nhóm bằng $S_{k,d}/\sum_j S_{j,d}$ khi mẫu số khác 0. Hai biểu đồ tròn biểu diễn riêng cơ cấu tiền vào và tiền ra. Thay tháng bằng quý chỉ thay khoảng lọc; một tổng theo quý không tạo thành chuỗi số liệu theo tháng.

## 4. Thiết kế phép tính và kết quả đã chạy

### 4.1. Vì sao thử cách đóng gói này?

Nếu chỉ mã hóa số tiền rồi gửi các nhóm dưới dạng nhãn rõ, TPP cộng được rất dễ nhưng đã đọc được loại giao dịch. Nếu chỉ gửi một mã số nhóm đã mã hóa, phép cộng mã số không trả lời được tổng tiền của nhóm; phải bổ sung cách kiểm tra thành viên. Phương án thử nghiệm để ngân hàng biến nhóm thành **tám chỉ báo 0/1 trước khi mã hóa**. Ví dụ rút tiền mặt: vị trí CASH bằng 1 và bảy vị trí còn lại bằng 0. Sau khi mã hóa, TPP nhân số tiền với từng cột chỉ báo, không cần rẽ nhánh theo loại thực. Đánh đổi là mỗi ngân hàng mang theo đủ tám vector nhóm, kể cả khi một nhóm không xuất hiện.[^exp]

Vì nhóm và chiều đều là bí mật, công thức thử nghiệm cần hai lớp nhân: số tiền × chỉ báo nhóm, rồi nhân với chỉ báo chiều để tách IN; lấy hiệu để ra OUT. Nếu ngân hàng tính sẵn tổng của từng nhóm rồi mã hóa, TPP chỉ cần cộng kết quả hai ngân hàng. Đối chứng này vẫn có thể đáp ứng báo cáo cố định và mục tiêu giấu nội dung; lợi ích riêng của phương án từng dòng là khảo sát xử lý thuộc tính mã hóa tại TPP. Chưa có phép đo trực tiếp chứng minh nó tốt hơn tổng hợp trước.[^exp][^famhe]

**CKKS hay BFV?** CKKS là nền tảng đã chạy, với hệ quả đo được là phải quản lý sai số và hệ số scale.[^ckks][^measure] BFV hỗ trợ phép cộng/nhân số nguyên theo modulo bản rõ; nếu chọn BFV phải giới hạn miền để tổng không bị cuộn modulo và chọn tham số bảo đảm giải mã đúng.[^bfv] Tiền VND và chỉ báo là số nguyên, còn tỷ trọng được chia sau giải mã: đây là lý do BFV là đối chứng có ý nghĩa. Việc dùng CKKS hiện nay chứng minh tính khả thi của một cách triển khai, không chứng minh CKKS là lựa chọn bắt buộc hoặc nhanh hơn.

### 4.2. Mạch và phép đo

Mỗi ngân hàng trong thử nghiệm gửi 10 vector mã hóa: số tiền A, chỉ báo chiều D (1 = IN) và tám cột chỉ báo nhóm Cₖ. Vị trí các cột là công khai; giá trị chỉ báo từng giao dịch được mã hóa. Với từng nhóm, TPP tính theo từng vị trí G = A × Cₖ, I = G × D, O = G − I; sau đó cộng các vị trí và cộng kết quả giữa hai ngân hàng. Việc luôn có đủ tám cột tránh biểu diễn tình trạng “không có giao dịch nhóm k” bằng một cột bị thiếu. Phần đếm có công thức thiết kế ở mục 3 nhưng **chưa được chạy bằng HE**.[^exp]

**Cấu hình thực nghiệm.** OpenFHE-Python 1.6.1.0.24.4, Ubuntu 24.04, một luồng OpenMP, ring dimension 16.384; mỗi ngân hàng dùng 256 vị trí logic. Tiền chia 1.000.000 trước mã hóa và đổi lại sang VND sau giải mã. Sau cộng slot, mạch giữ vị trí kết quả và dùng mặt nạ cho các vị trí còn lại. Các vị trí điền 0 phục vụ đóng gói; thiết kế không cam kết che số giao dịch. Các vai trò được mô phỏng bằng hàm trong một tiến trình.[^exp]

Bảng sau trích từ kết quả đo của hai cấu hình.[^measure]

| Thước đo | Kết quả thực nghiệm | Cách đọc |
|---|---:|---|
| Scaling 40 bit | 3/8 lượt đạt; sai số lớn nhất trên ba lượt đủ 200 dòng: 3,91738 VND | Không đạt tiêu chí tạm thời ở tất cả lượt |
| Scaling 50 bit | 8/8 lượt đạt; sai số tương ứng 0,00347 VND | Trong dữ liệu và cấu hình đã chạy |
| Mã hóa hai ngân hàng / tính tại TPP / giải mã tại client | 0,162 / 1,689 / 0,173 giây | Trung vị ba lượt 200 dòng ở 50 bit; chưa gồm truyền mạng, tuần tự hóa hay cấp khóa |
| Bản mã đầu vào / kết quả 16 tổng | 20,021 / 8,019 MiB | Kích thước tuần tự hóa; khóa đánh giá là chi phí thiết lập riêng |

Ngưỡng thử nghiệm là sai số từng tổng và độ lớn từng slot dư không quá 1 VND, không phải chuẩn nghiệp vụ. Tám lượt gồm ba lượt đủ dữ liệu và năm trường hợp: hai ngân hàng rỗng, một giao dịch phí, hai giao dịch phí giống nhau, chỉ A, chỉ B.[^exp] Chưa đo trên dịch vụ phân tán; chưa xác nhận cách ly khóa bằng hệ điều hành. CKKS là phương án **đã chạy**, chưa có kết quả so sánh để chọn dứt điểm CKKS hay BFV cho khối lượng công việc số nguyên. Với báo cáo cố định, ngân hàng cũng có thể tổng hợp cục bộ rồi mã hóa; vì vậy chưa thể kết luận nhân trên từng dòng tại TPP là cách duy nhất hoặc rẻ nhất.

## 5. Sơ đồ luồng dữ liệu (DFD)

Bốn hình dùng chung với bản DFD riêng: hình 3 đặc tả đường cấp khóa mới; hình 2 giữ D1 là kho bản mã **kết quả**.[^dfd][^owasp]

**Kiến trúc mục tiêu để phân tích đe dọa.** Hệ thống được phân rã là dịch vụ TPP; client, ngân hàng và provisioning server là tác nhân ngoài đối với TPP. Hình 3 và 4 đổi phạm vi để giải thích nguồn gốc khóa và nơi đọc kết quả. A/B là hai ngân hàng độc lập, mỗi ngân hàng chỉ đọc sổ giao dịch của mình.

**Cách đọc.** Chữ nhật: tác nhân ngoài; hình tròn: tiến trình; hình trụ: kho dữ liệu; khung nét đứt: miền tin cậy; mũi tên một chiều: dữ liệu được truyền theo hướng mũi tên. Mã F/K là định danh luồng, không phải thứ tự thực hiện. DFD không biểu diễn trình tự thời gian.

### 5.1 · Ngữ cảnh của dịch vụ TPP

```mermaid
flowchart TB
C["Client của khách hàng"]
B["API ngân hàng (A hoặc B)"]
K["Provisioning server"]
T(("0. Tạo và cung cấp báo cáo mã hóa"))
C -->|"F1 · Ngân hàng và kỳ báo cáo"| T
T -->|"F2 · Kỳ cần truy vấn"| B
B -->|"F3 · Bản mã giao dịch"| T
K -->|"F4 · Khóa đánh giá và ngữ cảnh HE"| T
C -->|"F8 · Yêu cầu xem lại báo cáo"| T
T -->|"F5 · Bản mã báo cáo"| C
```

F2 và F3 lặp riêng cho từng ngân hàng được chọn. Khi xem lại (F8), TPP trả bản báo cáo đã lưu (F5) nếu người yêu cầu có quyền và báo cáo còn hạn; không phát sinh F2/F3. Sơ đồ biểu diễn các luồng thành công.

### 5.2 · Phân rã dịch vụ TPP

```mermaid
flowchart TB
subgraph Z["TPP · honest-but-curious"]
T(("1.0 Thu nhận dữ liệu theo kỳ"))
S[("D1 · Báo cáo đã mã hóa")]
R(("3.0 Kiểm tra quyền, hạn và trả báo cáo"))
V(("2.0 Tổng hợp theo nhóm và chiều"))
end
style Z fill:transparent,stroke:#50677c,stroke-dasharray:6 4
C["Client của khách hàng"]
B["API ngân hàng (A hoặc B)"]
K["Provisioning server"]
C -->|"F1 · Ngân hàng và kỳ báo cáo"| T
T -->|"F2 · Kỳ cần truy vấn"| B
B -->|"F3 · Bản mã giao dịch"| T
T -->|"F6 · Lô bản mã trong bộ nhớ"| V
V -->|"F7 · Báo cáo mã hóa và metadata truy xuất"| S
C -->|"F8 · Yêu cầu xem lại báo cáo"| R
S -->|"F9 · Báo cáo mã hóa và metadata truy xuất"| R
R -->|"F5 · Bản mã báo cáo"| C
K -->|"F4 · Khóa đánh giá và ngữ cảnh HE"| V
V -->|"F5 · Bản mã báo cáo"| C
```

**Tạo mới:** TPP xử lý lô đầu vào trong bộ nhớ, trả kết quả mã hóa cho client và lưu kết quả vào D1. Lần trả đầu không phải đọc lại D1. Không lưu lô giao dịch vào D1 hoặc nhật ký.
    
**Xem lại:** tiến trình 3.0 chỉ trả cùng bản mã đã lưu nếu đúng người có quyền và còn hạn; nếu không thì không trả bản mã. Đây là ảnh chụp kết quả tại lúc tạo. Muốn cập nhật phải yêu cầu tạo mới. Hết hạn truy xuất ở TPP không thu hồi bản khách hàng đã tải, cũng không tự chứng minh dữ liệu đã bị xóa.

**Hai góc quan sát:** TPP đang chạy thấy F3/F6 và metadata đầu vào. Người chỉ có bản sao D1 thấy bản mã báo cáo cùng metadata truy xuất lưu kèm, không thấy lô giao dịch theo thiết kế này.

### 5.3 · Cấp bộ khóa CKKS cho một khách hàng

Đọc từ **K1**: client yêu cầu cấp khóa và đưa thông tin để enclave bọc bí mật cho đúng thiết bị. Có **hai loại khóa khác nhau**: bộ khóa CKKS dùng cho dữ liệu ngân hàng; khóa nhận của thiết bị dùng để mở gói chứa SK. Khóa mở gói không phải SK của CKKS, và không được chuyển cho PS.

```mermaid
flowchart TB
subgraph ZC["Thiết bị khách hàng"]
C(("Yêu cầu cấp khóa và xác minh gói nhận"))
S[("D2 · Kho SK của client")]
end
subgraph ZP["Provisioning server"]
P(("Điều phối và chuyển gói theo vai trò"))
subgraph ZE["Enclave · miền tin cậy riêng"]
G(("Kiểm tra yêu cầu, sinh bộ khóa và bọc SK"))
end
end
style ZC fill:transparent,stroke:#50677c,stroke-dasharray:6 4
style ZP fill:transparent,stroke:#50677c,stroke-dasharray:6 4
style ZE fill:transparent,stroke:#20715b,stroke-dasharray:6 4
B["Ngân hàng A hoặc B"]
V["TPP"]
C -->|"K1 · Yêu cầu và khóa nhận đã xác thực"| P
P -->|"K1a · Yêu cầu gốc có thể kiểm chứng"| G
G -->|"K3 · Ba gói có bằng chứng nguồn"| P
P -->|"K6 · Gói SK đã bọc cho client"| C
C -->|"K2 · SK sau khi xác minh và mở bọc"| S
P -->|"K4 · PK và ngữ cảnh HE"| B
P -->|"F4 · Khóa đánh giá và ngữ cảnh HE"| V
```

**Ai được thấy SK rõ?** Trong kiến trúc đích, OpenFHE trong enclave sinh PK, SK và các EK cho riêng một khách hàng. SK rõ tồn tại trong enclave khi sinh khóa và bọc; chính sách thiết kế không cho xuất SK rõ hoặc lưu một bản dự phòng ở PS. Bên ngoài enclave, tiến trình điều phối chỉ chuyển các gói. Client kiểm tra gói trước khi chấp nhận, mở bọc bằng bí mật của thiết bị rồi lưu SK ở D2. Chỉ client thực hiện giải mã **báo cáo**. Hai ngân hàng cùng nhận một PK; không có khóa tập thể hay bước chuyển khóa giữa các ngân hàng.

**Điều kiện để tin đường cấp khóa.** Enclave phải tự kiểm tra liên kết đã xác thực giữa khách hàng, khóa nhận của thiết bị và yêu cầu còn hiệu lực; không tin riêng nhãn do host chuyển vào. Chiều ngược lại, client, ngân hàng và TPP cần xác minh được gói dành cho vai trò của mình thuộc cùng bộ khóa và đúng ngữ cảnh. Bằng chứng nguồn phải gắn với nội dung gói và lần cấp cụ thể; một chứng nhận đúng enclave nhưng không ràng buộc gói trả ra là chưa đủ. Đây là yêu cầu của thiết kế; định dạng gói, cơ chế đăng ký thiết bị và nền tảng enclave vẫn để mở. RFC 9334 phân biệt bằng chứng, điểm xác minh, chính sách chấp nhận và độ mới; không quy định giao thức cấp khóa CKKS này.[^rats]

### 5.4 · Đọc báo cáo trên thiết bị khách hàng

```mermaid
flowchart TB
subgraph Z["Thiết bị khách hàng · client tin cậy"]
S[("D2 · Kho khóa bí mật")]
V(("Giải mã và lập biểu đồ"))
end
style Z fill:transparent,stroke:#50677c,stroke-dasharray:6 4
T["TPP"]
U["Khách hàng"]
T -->|"F5 · Bản mã báo cáo"| V
S -->|"K5 · SK cục bộ"| V
V -->|"R1 · Báo cáo rõ trên màn hình"| U
```

F5 đi qua biên TPP–client khi vẫn là bản mã. Tại lần đọc, SK được lấy từ D2 và báo cáo được giải mã trên client; không cần gọi lại enclave. Người dùng đọc kết quả hiển thị trên thiết bị.

### 5.5 · Từ điển dữ liệu và giới hạn

| Luồng | Nội dung và chủ thể được đọc |
|---|---|
| F1–F2 | Client chọn ngân hàng và thời gian bắt đầu/kết thúc. TPP biết hai thông tin này; từng ngân hàng nhận truy vấn cho chính nó. |
| F3, F6 | Ngân hàng lọc theo kỳ, phân loại và mã hóa bằng cùng PK của khách hàng. Số tiền, chiều IN/OUT và chỉ báo nhóm nằm trong bản mã; từ điển tám nhóm, ngân hàng nguồn và số bản ghi được phép lộ. Không đặt nhãn nhóm thật của từng dòng trong metadata. |
| F4 | EK là các khóa đánh giá cần cho mạch đã chọn. Ngữ cảnh HE là tham số công khai dùng chung. TPP không cần được cấp PK hay SK. |
| F5 | Đầu ra thiết kế: tổng tiền và số giao dịch cho 8 nhóm × 2 chiều, ở dạng mã hóa. Chỉ client giải mã, tính tỷ trọng/trung bình khi mẫu số khác 0 và vẽ biểu đồ; không có luồng gửi kết quả rõ lại TPP. Prototype CKKS hiện mới thử phần tổng. |
| F7, F9 | Bản mã kết quả và metadata tối thiểu để tìm báo cáo, kiểm tra quyền đọc và thời điểm hết hạn. Không lưu SK, giá trị tổng/đếm rõ hoặc bản mã từng giao dịch trong D1. |
| F8 | Yêu cầu đọc một báo cáo đã có, trong ngữ cảnh khách hàng đã xác thực. Phương thức xác thực nằm ngoài sơ đồ. |
| K1, K1a | Yêu cầu cấp bộ khóa cho một khách hàng: khóa nhận công khai của thiết bị và bằng chứng gắn với danh tính, yêu cầu hiện tại. Trên K1a, enclave kiểm tra bằng chứng từ nguồn tin cậy độc lập với lời khai của host. |
| K3 | Từ enclave ra host: gói PK cho ngân hàng, gói EK cho TPP và gói chứa SK đã bọc cho thiết bị. Thông tin kiểm chứng đi kèm gắn nội dung, khách hàng, phiên bản bộ khóa, ngữ cảnh và bên nhận/vai trò. Không có SK rõ. |
| K4, F4, K6 | Host chuyển đúng phần của K3: cùng PK và ngữ cảnh đến A/B; EK và ngữ cảnh đến TPP; SK đã bọc đến đúng client. Mỗi bên xác minh phần của mình trước khi dùng. |
| K2, K5 | SK rõ chỉ đi từ tiến trình mở bọc đến D2 (ghi) và từ D2 đến tiến trình giải mã trên thiết bị (đọc). Hai luồng này không qua mạng. |

**Giả định:** client thực thi mã đáng tin cậy dù giao diện do TPP cung cấp; ngân hàng phân loại và mã hóa đúng; kênh truyền được xác thực và bảo vệ. TPP tuân thủ phép tính nhưng có thể phân tích những gì nó quan sát. DFD mô tả đích thiết kế, không chứng minh tính bí mật, tính đúng của kết quả hay kháng lượng tử đầu cuối. Không phụ thuộc vào lựa chọn cuối cùng giữa BFV và CKKS.

**Nguồn ký pháp:** [OWASP Threat Modeling Cheat Sheet, mục System Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) và [CMS Threat Modeling Handbook, mục Data Flow Diagram](https://security.cms.gov/learn/cms-threat-modeling-handbook). Kiến trúc, vai trò và luồng cụ thể là thiết kế của đồ án.


**Giới hạn bằng chứng.** Bốn hình là kiến trúc đích. Thí nghiệm hiện có chạy OpenFHE trong một tiến trình; nó chưa chạy keygen trong enclave, chưa triển khai bọc khóa, xác thực thiết bị hoặc remote attestation. Tách hàm hay chạy mô phỏng chỉ giúp kiểm tra hợp đồng thông điệp, không chứng minh host không đọc được bộ nhớ. Thiết kế không cam kết khôi phục SK đã mất, an toàn trước lỗi enclave/kênh kề hoặc an toàn hậu lượng tử của đường giao SK.

## 6. Threat model: bảo vệ nội dung giao dịch trước TPP

### 6.1. Phương pháp và mục tiêu

Phân tích dùng một mô hình hệ thống (mục 5), hai đối thủ quan sát dữ liệu (A/B), một tình huống kiểm tra biên cấp khóa (C) và một bảng mối đe dọa. Với mỗi tương tác, nhóm xác định dữ liệu đối thủ quan sát được, phần được phép lộ và thuộc tính bị mất nếu thiết kế sai. Cách xét lần lượt bên gửi, đường truyền và bên nhận tham chiếu LINDDUN; nhóm tập trung vào khả năng liên kết, phát hiện sự hiện diện và tiết lộ dữ liệu.[^lind] Riêng tại đường cấp khóa và đường xem lại báo cáo, nhóm dùng câu hỏi về mạo danh, sửa đổi và quyền truy cập của STRIDE.[^stride] Đây là lựa chọn có giới hạn cho đồ án, không phải đánh giá toàn bộ LINDDUN PRO, STRIDE hay rủi ro doanh nghiệp.

**Lý do chọn cách phân tích này.** Mối đe dọa trung tâm không cần một TPP làm sai giao thức: một ngân hàng chỉ gửi cột CASH khi khách hàng rút tiền cũng đã tiết lộ sự kiện. Câu hỏi *detecting* của LINDDUN trực tiếp làm lộ lỗi thiết kế đó.[^lind] Ngược lại, khi ngân hàng cầm đúng định dạng PK nhưng sai chủ sở hữu, câu hỏi về giả mạo hoặc thay đổi luồng cấp khóa của STRIDE thích hợp hơn.[^stride] PASTA liên kết mục tiêu nghiệp vụ, kịch bản tấn công và tác động qua bảy giai đoạn; đề tài hiện có giao thức và phép đo để phân tích rò rỉ, nhưng không có số liệu vận hành của một TPP thật để xếp hạng tác động kinh doanh.[^pasta] Vì vậy nhóm dùng chung một DFD và một bảng mối đe dọa, không tuyên bố áp dụng trọn ba phương pháp. Lý do tách đối thủ A/B là **khác quyền quan sát**, không phải để tăng số kịch bản: A thấy F3, B không thấy F3 trong D1.

**Mục tiêu.** Đối với hai lịch sử có cùng thông tin được phép lộ, TPP không được biết thêm số tiền, chiều, nhóm của từng giao dịch, sự xuất hiện của một nhóm hoặc giá trị báo cáo từ giao thức. Ví dụ, biết công thức tính tổng tiền vay là được phép; biết kết quả tổng tiền vay khác 0 là vượt phạm vi. Nếu một thuộc tính đã được suy ra trực tiếp từ thông tin công khai (chẳng hạn kỳ có 0 giao dịch) thì không đặt yêu cầu che hệ quả đó. Mục tiêu này là yêu cầu để đánh giá, chưa phải định lý bảo mật.[^dfd]

### 6.2. Đối thủ, tài sản và ranh giới

| Tình huống | Có thể quan sát | Không giả định có | Mục tiêu cần đánh giá |
|---|---|---|---|
| **A — TPP bán trung thực** | Yêu cầu và kỳ; ngân hàng nguồn; số bản ghi; từ điển nhóm; EK, tham số công khai; đầu vào, trung gian, kết quả ở dạng bản mã; metadata, log và D1 thuộc TPP | SK, quyền đọc bộ nhớ client/ngân hàng, kết quả giải mã; không sửa giao thức, không thông đồng với bên giữ bản rõ | Ngay cả khi xử lý đúng, không nhận thêm thông tin tài chính ngoài phần được phép lộ |
| **B — người có bản sao D1** | Bản mã báo cáo đã lưu, sự tồn tại và số lượng mục lưu, metadata truy xuất thực sự có trong bản sao | RAM, log riêng của TPP, API ngân hàng, lô đầu vào F3, SK hoặc quyền chủ động gửi yêu cầu | Không đọc được các giá trị báo cáo; xác định chính xác metadata nào vẫn lộ khi kho bị sao chép |
| **C — host điều phối không đáng tin đối với khóa** | Thấy yêu cầu, PK, EK, metadata và SK đã bọc trên K3/K6; có thể chuyển nhầm, sửa, phát lại hoặc giữ gói | Không chiếm enclave, client, bí mật mở bọc hay nguồn xác thực độc lập; không kiểm soát bên xác minh | Host không lấy được SK rõ; bên nhận từ chối gói bị thay hoặc sai người. Không cam kết dịch vụ luôn sẵn sàng. |

A và B là **hai tập khả năng quan sát**, không phải hai giai đoạn của một cuộc tấn công. B không đương nhiên biết số giao dịch từng ngân hàng chỉ vì A biết số này. Ngược lại, kiểm tra D1 sạch không đủ để kết luận A không học được gì trong lúc tính. Mô hình bán trung thực phù hợp với bối cảnh sử dụng HE mà OpenFHE mô tả; việc áp dụng cho toàn bộ dịch vụ còn phụ thuộc giả định kiến trúc.[^ofhe][^dfd]

C là tình huống riêng để kiểm tra tuyên bố về provisioning, không tăng quyền của A hoặc B. Ngân hàng giữ bản rõ trong miền của mình; client giữ SK sau khi nhận. Enclave được tin cậy **trong thời gian sinh và bọc**; việc xác minh nguồn gói, liên kết thiết bị và độ mới không được dựa riêng vào host. Nếu host cũng có quyền tự xác nhận khóa thiết bị hoặc sửa chính sách của bên xác minh thì mục tiêu đối với C không còn cơ sở.[^rats] Khóa công khai không cần giữ bí mật nhưng phải thuộc đúng khách hàng. Mã client dù do TPP cung cấp vẫn được giả định đáng tin khi chạy. Nếu TPP được phép thay mã client để lấy SK hoặc kết quả rõ, giả định A không còn đúng. Tương tự, không dùng mô hình này để tuyên bố chống TPP cố ý trả kết quả sai, thiết bị khách hàng bị chiếm quyền hoặc các bên thông đồng.[^dfd][^ofhe]

### 6.3. Các tình huống cần kiểm tra

Các dòng dưới đây là **kịch bản thiết kế và tiêu chí nghiệm thu đề xuất**, không phải lỗi đã xác nhận. Mã luồng và kho theo mục 5.[^dfd] Các kiểm tra về quyền đọc và liên kết khóa còn bảo vệ ranh giới của hệ thống; chúng không giả định đối thủ B có quyền gọi API.

| ID · vị trí | Điều gì có thể sai và hệ quả | Yêu cầu thiết kế | Bằng chứng cần thu |
|---|---|---|---|
| T1 · F3/F6, ngân hàng → TPP | Chỉ gửi cột khoản vay khi có giao dịch vay. A phát hiện sự kiện dù tất cả giá trị đều mã hóa. | Với cùng số bản ghi và tham số, giữ cùng sơ đồ cột, cách chia lô và nhãn công khai; mã hóa cả chỉ báo bằng 0. | Hai bộ dữ liệu đối chứng ở mục 6.4; đối chiếu phần bao gói mà TPP thấy. |
| T2 · F3/F6, giá trị trùng | Dùng một token ổn định cho loại thực của từng dòng hoặc tái sử dụng một bản mã như nhãn. A liên kết được các dòng cùng nhóm. | Dùng cột chỉ báo mã hóa; không đính kèm nhãn thật, hash cố định của nhãn hay bảng ánh xạ theo từng dòng. | Rà schema, đường tạo payload và log; kiểm tra với hai giao dịch cùng nhóm. Bản mã khác byte không đủ chứng minh an toàn. |
| T3 · tính toán, F5 | TPP nhận lại số đã giải mã từ tính năng biểu đồ, telemetry hoặc lỗi client. A thấy kết quả dù không có SK. | Giải mã và dựng biểu đồ trên client; không gửi số đã giải mã về evaluator. Phản hồi giải mã trong CKKS cần được xét riêng.[^ofhe] | Kiểm tra các thông điệp đi ra khỏi client khi mở, xem lại báo cáo và khi gặp lỗi. |
| T4 · F7/F9, D1 | Bản mã kết quả an toàn nhưng trường phụ lưu tổng, số lượng theo nhóm hoặc cờ “có khoản vay”. B đọc trực tiếp trường phụ. | Chỉ ghi bản mã kết quả và metadata cần để tra cứu, kiểm tra quyền, thời hạn. Không lưu lô đầu vào hoặc SK vào D1. | Đối chiếu schema và bản xuất D1 sau khi tạo hai báo cáo; liệt kê từng trường rõ và lý do cần giữ. |
| T5 · K3/K4/F4 | A/B nhận PK đúng định dạng nhưng của người khác; TPP có thể nhận EK của bộ khác và cho kết quả không dùng được. | Kiểm tra nguồn của gói, khách hàng, vai trò, định danh bộ khóa và ngữ cảnh trước khi mã hóa/đánh giá. | Hoán đổi gói của hai khách hàng; thử riêng EK sai bộ. Bên nhận phải từ chối trước thao tác HE; ca đúng vẫn cho tổng tham chiếu. |
| T6 · F8/F9/F5 | Dịch vụ trả bản mã đã lưu cho sai người hoặc sau khi hết hạn. Dù không giải mã được, người nhận có thể biết báo cáo tồn tại. | Chỉ trả bản mã khi đúng quyền và còn hạn; không nhầm “xem lại” với “tính lại”. | Ba ca: đúng quyền còn hạn, sai người, hết hạn. Chỉ ca đầu nhận đúng bản mã cũ; không gọi lại ngân hàng. |
| T7 · D2 và biên client–TPP | SK được triển khai cùng backend. Bản mã khi đó không còn tách khỏi khả năng giải mã của A. | Sau cấp phát, lưu SK ở D2; TPP chỉ được cấp EK và ngữ cảnh. | Chạy client và TPP ở miền quyền riêng; kiểm kê tệp, quyền đọc và dữ liệu được truyền. Việc tách hàm trong cùng tiến trình chưa đáp ứng phép kiểm tra này.[^exp] |
| T8 · K1/K1a/K6 — sai khóa nhận | Host thay khóa nhận của thiết bị: enclave thật có thể bọc SK cho người khác. | Enclave xác minh liên kết khách hàng–khóa nhận và tính hợp lệ của yêu cầu độc lập với host; client kiểm tra gói thuộc lần cấp của mình trước khi ghi D2. | Đổi khóa nhận với cùng danh tính: không được xuất gói SK cho khóa thay thế. Với gói đúng, chỉ thiết bị dự kiến mở được; chuyển nguyên gói cho thiết bị khác không làm lộ SK. |
| T9 · K3/K6 — giả nguồn hoặc phát lại | Gói cũ, gói bị sửa hoặc kết quả từ mã enclave ngoài chính sách được chấp nhận như lần cấp hiện tại. | Xác minh nguồn gắn với nội dung, phiên bản và lần cấp; kiểm tra độ mới theo chính sách. Attestation chỉ là cơ sở đánh giá môi trường theo chính sách, không tự xác thực người nhận.[^rats] | Thử ba ca riêng: sửa gói, phát lại gói của lần cấp trước, bằng chứng không đạt chính sách. Không chấp nhận bộ khóa mới, không ghi đè D2; SK hợp lệ cũ vẫn dùng được với báo cáo tương ứng. |
| T10 · biên enclave–host, K3 | Đường lỗi, log hoặc giao diện xuất khóa đưa SK rõ ra host. Khi đó bọc đúng người nhận cũng không còn đủ. | Sinh và bọc bên trong enclave; giới hạn dữ liệu đầu ra kể cả khi lỗi, không ghi SK vào log/dump hoặc lưu bản dự phòng tại PS. | Kiểm tra giao diện xuất và dữ liệu host đọc được ở ca thành công, lỗi và khởi động lại. Chỉ mô phỏng: kiểm được schema/log; enclave thật: cần thêm bằng chứng cô lập, cấu hình và chính sách xác minh. Không thấy SK trong log không chứng minh không có kênh phụ. |

**Giới hạn của C.** SK rõ tất yếu xuất hiện trong enclave khi sinh. Nếu chính mã trong enclave bị sửa mà vẫn được chấp nhận, nền tảng cách ly hỏng, hoặc thiết bị người dùng bị chiếm, mô hình này không bảo vệ được SK. Host có thể từ chối chuyển gói gây gián đoạn; phát hiện/từ chối gói sai không khôi phục tính sẵn sàng. Đồ án không đặt mục tiêu xử lý kênh kề, khôi phục khóa hay chứng minh giao thức cấp khóa kháng lượng tử đầu cuối.[^dfd][^rats]


### 6.4. Ca kiểm tra mẫu: TPP có biết kỳ này phát sinh giao dịch vay?

1. **Chuẩn bị.** Tạo hai bản của cùng bộ giao dịch thử với cùng ngân hàng, kỳ, số bản ghi, số tiền và chiều. Trong bộ X₀ không có giao dịch thuộc LOAN_PRINCIPAL; ở X₁ đổi nhóm của đúng một dòng từ TRANSFER sang LOAN_PRINCIPAL. Giữ nguyên tham số HE và cách chia lô. Dùng đáp án rõ độc lập để biết kết quả nào phải đổi.
2. **Quan sát như A.** Đối chiếu số cột, số lô theo ngân hàng, nhãn trường, metadata, log và thông điệp client gửi về. Sự hiện diện của cột công khai LOAN_PRINCIPAL ở *cả hai lần* là đúng thiết kế. Nếu riêng X₁ có thêm trường hay thông điệp tiết lộ nhóm, T1 không đạt. Không so hai chuỗi byte bản mã để quyết định chúng có cùng bản rõ hay không.
3. **Quan sát như B.** Chỉ lấy bản xuất D1 của hai lần. Loại khỏi phép so những khác biệt dự kiến như mã báo cáo, thời hạn hoặc bản thân byte ciphertext. Kiểm tra không có lô đầu vào, cờ có khoản vay, số đếm hay số tiền rõ. Ghi lại metadata vẫn còn, kể cả sự tồn tại của báo cáo.
4. **Đối chứng phía client.** Giải mã tại client và kiểm tra tổng của đúng nhóm, đúng chiều thay đổi theo giao dịch đã sửa. Khi triển khai phần đếm, kiểm tra thêm nhóm nguồn giảm một, nhóm đích tăng một. Một hệ thống luôn trả cùng kết quả không được coi là “đạt riêng tư” nhờ không biểu lộ khác biệt.
5. **Phạm vi kết luận.** Nếu đạt, ghi “không thấy tín hiệu phân biệt qua các trường và hành vi đã kiểm tra”. Không ghi “hai quan sát không thể phân biệt về mật mã”. Ca thử này chưa đo các kênh phụ như thời gian hay truy cập bộ nhớ, và chưa được báo cáo là đã chạy.

### 6.5. Tình trạng bằng chứng và bước tiếp theo

| Đã có | Chưa có; việc tiếp theo |
|---|---|
| DFD thể hiện vị trí SK, đường cấp EK, D1 lưu kết quả và hai luồng tạo/xem lại.[^dfd] | Chốt danh sách metadata thật của thông điệp và D1; kiểm tra từng trường theo T1–T4. |
| Dữ liệu giả, đáp án rõ và kết quả 16 tổng trên OpenFHE; có kiểm tra slot dư và trường hợp giao dịch trùng.[^data][^exp] | Chạy riêng ca quyền riêng tư ở mục 6.4. Ca giao dịch trùng hiện có chỉ kiểm tra kết quả số học; chưa chứng minh không liên kết được giao dịch. |
| Thiết kế hai ngân hàng dùng cùng PK và hàm evaluate không nhận SK.[^dfd][^exp] | Tách miền thực thi, kiểm tra liên kết khóa và quyền xem lại; bổ sung bằng chứng tương ứng T5–T7. |
| Đã đặc tả K1/K1a/K3/K6, quyền của host và điều kiện loại gói sai; chưa có demo cấp khóa bảo vệ bằng enclave. | Trước tiên chạy các ca đúng/sai T8–T10 bằng hai thiết bị thử. Nếu chỉ mô phỏng, báo cáo kết quả chức năng. Chỉ đánh giá cách ly host sau khi có enclave thật, bằng chứng attestation gắn với nguồn gói và chính sách xác minh độc lập. |

Ở giai đoạn đồ án chuyên ngành, kết quả có thể bảo vệ trước hội đồng là **thiết kế đã đặc tả được tài sản, đối thủ, ranh giới và điều kiện bác bỏ**, cùng bằng chứng ban đầu về tính đúng và chi phí số học. Sang giai đoạn triển khai phân tán, chính các điều kiện trên sẽ quyết định phép thử cần chạy. Chưa có chứng minh an toàn hình thức, đo đạc mạng đầu cuối hoặc kết luận hệ thống ngân hàng triển khai thực tế đáp ứng các thuộc tính trên.[^exp]

## Tài liệu và bằng chứng đối chiếu

[^ob]: [Open Banking UK, Read/Write API v4.0, Transactions — Account Information](https://openbankinguk.github.io/read-write-api-site3/v4.0/resources-and-data-models/aisp/Transactions.html). Nguồn về cấu trúc giao dịch, không quy định bộ tám nhãn của đồ án.
[^ckks]: [Cheon và cộng sự, *Homomorphic Encryption for Arithmetic of Approximate Numbers*](https://eprint.iacr.org/2016/421).
[^data]: [Bộ 200 giao dịch, bảng nhóm và đáp án bản rõ](https://chatgpt.com/library?file_id=libfile_38124a392e9c8191b9d7218e2cf46583&account_id=personal), xem transactions.csv và expected_results.json.
[^exp]: [Gói thí nghiệm CKKS của đồ án](https://chatgpt.com/library?file_id=libfile_d80a461a11248191a85088100777f9be&account_id=personal), xem run_experiment.py, results_40bit.json, results_50bit.json và REPORT_vi.md. Số liệu là kết quả nội bộ, không phải benchmark từ bài báo.

[^dfd]: [DFD của đồ án, bản sửa ngày 08/11/2026](https://chatgpt.com/library?file_id=libfile_cde7bda50668819184aa5e0cb6616480&account_id=personal), hình 1–4 và từ điển dữ liệu. D1 là kho kết quả, D2 là kho SK trên client.
[^owasp]: [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), phần mô hình hóa hệ thống và các thành phần DFD. Nguồn cho phương pháp, không xác nhận triển khai của đồ án.
[^measure]: Trong [gói kết quả](https://chatgpt.com/library?file_id=libfile_d80a461a11248191a85088100777f9be&account_id=personal), đối chiếu hai JSON tại `configuration`, `results[].pass`, `max_absolute_error_vnd`, `timings_seconds`, `ciphertext_bytes`; đọc `limitations` cho giới hạn phép đo.

[^lind]: [LINDDUN PRO, mục *What is LINDDUN PRO?*](https://linddun.org/pro/) và [LINDDUN, *Threat types*](https://linddun.org/threat-types/). Tham chiếu cách xét tương tác và các loại linking, detecting, data disclosure; các tình huống T1–T10 do đồ án xây dựng.
[^stride]: [Microsoft, *Microsoft Threat Modeling Tool threats*](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats), bảng STRIDE. Nguồn cho câu hỏi rà soát an ninh; không xác nhận cơ chế xác thực của prototype.
[^ofhe]: [OpenFHE, *Security Notes for Homomorphic Encryption*](https://openfhe-development.readthedocs.io/en/latest/sphinx_rsts/intro/security.html), phần mở đầu về IND-CPA/semi-honest và *Notes specific to the CKKS scheme* về trường hợp chia sẻ kết quả giải mã. Không suy rộng cảnh báo này thành phát hiện tấn công đối với đồ án.

[^vn]: Ngân hàng Nhà nước Việt Nam, [Phụ lục kèm Thông tư 64/2024/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/01/64-nhnn-kem.pdf), Phụ lục 01, mục **3.7 — API lấy lịch sử giao dịch**, nhất là bảng phản hồi tr. 19–20. Nhận xét về enum chỉ áp dụng cho bảng này; không suy ra ngân hàng không lưu mã nội bộ.
[^au]: Australian Consumer Data Standards, [BankingTransactionV2](https://consumerdatastandardsaustralia.github.io/standards/#bankingtransactionv2), **Properties** và **Enumerated Values → type**. Tra riêng các thuộc tính amount, type, merchantCategoryCode. Đây là mô hình trao đổi dữ liệu của Úc.
[^btc]: ISO 20022, [External code sets → Bank Transaction Codes](https://www.iso20022.org/catalogue/additional-content-messages/external-code-sets); [Bank Transaction Code description, bản tháng 11/2025 (DOCX)](https://www.iso20022.org/sites/default/files/media/file/BTC_ExternalCodeListDescription_Nov2025.docx). Trong Word tìm “Principal Payment”, “Sub-Families for both Fixed Term Deposits”, “Cash Withdrawal”, “Payroll/Salary Payment”; đối chiếu cả họ và họ con. Mã ISO là bằng chứng nghiệp vụ tồn tại, không phải bảng ánh xạ bắt buộc cho prototype.
[^west]: Westpac, [ISO 20022 cash management — bảng ánh xạ mã sao kê](https://bankrec.westpac.com.au/docs/statements/iso/cash-management), tìm dòng **Fee / 015 / CAMT / ACCB / CHRG / DBIT**.
[^famhe]: Froelicher và cộng sự (2021), [*Truly privacy-preserving federated analytics for precision medicine with multiparty homomorphic encryption*](https://www.nature.com/articles/s41467-021-25972-y), DOI 10.1038/s41467-021-25972-y. Xem mô tả **collective aggregation** và **key switching**. Công trình được dùng để đối chiếu vị trí tính toán và quyền giải mã, không làm bằng chứng cho triển khai ngân hàng.
[^bfv]: Fan & Vercauteren (2012), [*Somewhat Practical Fully Homomorphic Encryption*](https://eprint.iacr.org/2012/144), phần định nghĩa không gian bản rõ và phép toán đồng cấu. Đây là căn cứ về số học modulo, không phải số đo BFV trên dữ liệu đồ án.
[^pasta]: VerSprite, [PASTA Threat Modeling](https://versprite.com/cybersecurity-listings/devsecops/pasta-threat-modeling/), phần mô tả phương pháp bảy giai đoạn và business impact. Quyết định không triển khai toàn bộ quy trình là quyết định về phạm vi của đề tài.

[^rats]: IETF, [RFC 9334, §3 – vai trò, §7 – mô hình tin cậy, §8 – bằng chứng/kết quả, §10 – độ mới](https://www.rfc-editor.org/rfc/rfc9334.html). Nguồn cho cách đặt điều kiện tin cậy; hình 3 và yêu cầu ràng buộc gói là thiết kế của nhóm.
