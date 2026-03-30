# A Quantum-Resilient and Privacy-Preserving Open Banking Framework

[![CI/CD Status](https://github.com/Pauln0503/open-finance-pqc-he-framework/actions/workflows/python-app.yml/badge.svg)](https://github.com/Pauln0503/open-finance-pqc-he-framework/actions)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

## 📖 Giới thiệu dự án (Project Overview)
Dự án nghiên cứu và phát triển (R&D) này cung cấp một bản thiết kế toàn diện nhằm phát triển framework chia sẻ dữ liệu an toàn trong hệ sinh thái Open Banking. Framework tích hợp kiến trúc lai (hybrid architecture) bao gồm:
* **Mật mã Hậu lượng tử (PQC):** Sử dụng cơ chế đóng gói khóa ML-KEM (FIPS 203) nhằm chống lại các cuộc tấn công lượng tử trên đường truyền (chiến lược Harvest Now, Decrypt Later).
* **Mã hóa Đồng hình (HE):** Áp dụng cấu trúc CKKS để cho phép bên thứ ba (TPP) tính toán phân tích trực tiếp trên dữ liệu mã hóa mà không cần giải mã.
* **Tuân thủ GRC:** Giải quyết các bài toán tuân thủ phức tạp giữa GDPR, PSD2, Nghị định 13/2023/NĐ-CP và Thông tư 64/2024/TT-NHNN.

## 📂 Cấu trúc Repository (Repository Structure)
Cấu trúc hiện tại được khởi tạo trong Sprint 1-2:

```text
open-finance-pqc-he-framework/
├── .github/workflows/        # Cấu hình CI/CD (GitHub Actions)
├── papers/
│   └── literature_review/    # Bảng ma trận tài liệu (matrix.md) 
├── docs/                     # Các tài liệu thiết kế hệ thống, proposal, GRC 
├── prototype/                # Mã nguồn mô phỏng API và module mã hóa (PQC/HE) 
├── datasets/                 # Dữ liệu tài chính giả lập 
├── experiments/              # Scripts đo lường hiệu năng và giả lập tấn công lượng tử 
├── scripts/                  # Shell scripts hỗ trợ build tự động 
├── notebooks/                # Jupyter notebooks hướng dẫn debug 
├── requirements.txt          # Danh sách dependencies của Python 
├── Dockerfile                # Cấu hình môi trường C++ & Python chung 
└── README.md                 # Tài liệu hướng dẫn dự án 
```

## 🚀 Cài đặt môi trường (Environment Setup)
Ngôn ngữ nền tảng của dự án là Python 3.10+. Ở giai đoạn hiện tại (Sprint 1-2), hệ thống đã thiết lập xong môi trường Docker để chạy thư viện mã hóa đồng hình TenSEAL.

**Hướng dẫn khởi tạo môi trường TenSEAL:**
1. Clone repository:
   ```bash
   git clone https://github.com/Pauln0503/open-finance-pqc-he-framework.git
   cd open-finance-pqc-he-framework
   ```
2. Build Docker image:
   ```bash
   docker build -t pqc-he-env .
   ```
3. Chạy container kiểm thử:
   ```bash
   docker run -d --name fhe-test-container pqc-he-env
   ```

## 📅 Lộ trình phát triển (Agile/Scrum Roadmap)
Dự án được quản lý theo phương pháp Agile trong 6 tháng (~24 Sprints).

- [x] **Tháng 1 (Sprint 1-2): Khởi động & Nền tảng**
  - [x] Khởi tạo Git Repo & luồng CI/CD.
  - [x] Cài đặt môi trường TenSEAL/OpenFHE (Dockerfile).
  - [x] Nghiên cứu nền tảng ML-KEM (FIPS 203) và FHE.
  - [x] Xây dựng Literature Matrix.
- [ ] **Tháng 1 (Sprint 3-4): Nền tảng Open Banking & GRC** 
- [ ] **Tháng 2 (Sprint 5-8): Core PQC & Tích hợp KEM** 
- [ ] **Tháng 3 (Sprint 9-12): Core FHE & Logic tính toán** 
- [ ] **Tháng 4 (Sprint 13-16): Tích hợp Hybrid PQC-FHE API** 
- [ ] **Tháng 5 (Sprint 17-20): Đánh giá Thực nghiệm & Giả lập Tấn công** 
- [ ] **Tháng 6 (Sprint 21-24): Hoàn thiện Bài báo Học thuật (IEEE)** 
```

