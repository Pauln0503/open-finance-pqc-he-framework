# A Quantum-Resilient and Privacy-Preserving Open Banking Framework
[![CI/CD Status](https://github.com/Pauln0503/open-finance-pqc-he-framework/actions/workflows/python-app.yml/badge.svg)](https://github.com/Pauln0503/open-finance-pqc-he-framework/actions)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

## 📖 Project Overview

This Research & Development (R&D) project provides a comprehensive blueprint for building a secure data-sharing framework within the Open Banking ecosystem. The framework integrates a hybrid architecture consisting of:

* **Post-Quantum Cryptography (PQC):** Utilizes the ML-KEM key encapsulation mechanism (FIPS 203) to defend against quantum attacks in transit (Harvest Now, Decrypt Later strategy).
* **Homomorphic Encryption (HE):** Applies the CKKS scheme to enable Third-Party Providers (TPPs) to perform analytical computations directly on encrypted data without decryption.
* **GRC Compliance:** Addresses complex compliance challenges spanning GDPR, PSD2, Decree 13/2023/ND-CP, and Circular 64/2024/TT-NHNN.

## 📂 Repository Structure

The current structure was initialized during Sprint 1-2:
```text
open-finance-pqc-he-framework/
├── .github/workflows/        # CI/CD configuration (GitHub Actions)
├── papers/
│   └── literature_review/    # Literature matrix table (matrix.md)
├── docs/                     # System design documents, proposals, GRC
├── prototype/                # API simulation source code and encryption modules (PQC/HE)
├── datasets/                 # Simulated financial data
├── experiments/              # Performance benchmarking scripts and quantum attack simulations
├── scripts/                  # Shell scripts for automated builds
├── notebooks/                # Jupyter notebooks for debugging guidance
├── requirements.txt          # Python dependencies list
├── Dockerfile                # Shared C++ & Python environment configuration
└── README.md                 # Project documentation
```

## 🚀 Environment Setup

The project's primary language is Python 3.10+. At the current stage (Sprint 1-2), the Docker environment for running the TenSEAL homomorphic encryption library has been fully configured.

**TenSEAL Environment Setup Guide:**

1. Clone the repository:
```bash
   git clone https://github.com/Pauln0503/open-finance-pqc-he-framework.git
   cd open-finance-pqc-he-framework
```

2. Build the Docker image:
```bash
   docker build -t pqc-he-env .
```

3. Run the test container:
```bash
   docker run -d --name fhe-test-container pqc-he-env
```

## 📅 Agile/Scrum Roadmap

The project is managed using Agile methodology over 6 months (~24 Sprints).

- [x] **Month 1 (Sprint 1-2): Kickoff & Foundation**
  - [x] Initialize Git Repo & CI/CD pipeline.
  - [x] Set up TenSEAL/OpenFHE environment (Dockerfile).
  - [x] Research ML-KEM (FIPS 203) and FHE fundamentals.
  - [x] Build Literature Matrix.
- [ ] **Month 1 (Sprint 3-4): Open Banking Foundation & GRC**
- [ ] **Month 2 (Sprint 5-8): Core PQC & KEM Integration**
- [ ] **Month 3 (Sprint 9-12): Core FHE & Computation Logic**
- [ ] **Month 4 (Sprint 13-16): Hybrid PQC-FHE API Integration**
- [ ] **Month 5 (Sprint 17-20): Experimental Evaluation & Attack Simulation**
- [ ] **Month 6 (Sprint 21-24): Academic Paper Finalization (IEEE)**
