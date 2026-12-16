"""Các hàm dùng chung: tạo mẫu, chia dữ liệu, chuẩn hóa quy mô, thước đo, mô hình cơ sở, bộ giải LAD."""
import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, MODELS, RESULTS, FIGURES = (ROOT / d for d in ["data", "models", "results", "figures"])
CATS = ["IN_REG", "IN_OTH", "OUT_FIX", "OUT_VAR", "OUT_TRF"]
UNIT = 1000.0          # mọi giá trị đổi sang đơn vị nghìn (Mục 5.2, bước 3)
L = 12                 # số tháng đầu vào
TRAIN_END, TEST_START = pd.Period("1997-12", "M"), pd.Period("1998-01", "M")


def load():
    return pd.read_parquet(DATA / "berka_monthly.parquet"), pd.read_parquet(DATA / "moneydata_monthly.parquet")


def build(m, L=L):
    """Mỗi mẫu = (tài khoản, tháng t), chỉ tạo khi có đủ L tháng trước t.
    X[:, 12k + (j-1)] = nhóm k ở tháng t-j (j = 1..12); X[:, 60] = số dư cuối tháng t-1.
    Y[:, k] = giá trị thật của nhóm k ở tháng t. Đơn vị: nghìn."""
    Xs, Ys, meta = [], [], []
    for a, d in m.groupby("acct", sort=False):
        C = d[CATS].to_numpy() / UNIT
        B = d["BAL_END"].to_numpy() / UNIT
        ym = d["ym"].to_numpy()
        for t in range(L, len(d)):
            lag = C[t - L:t][::-1]                       # hàng 0 = tháng t-1
            Xs.append(np.concatenate([lag.T.ravel(), [B[t - 1]]]))
            Ys.append(C[t])
            meta.append((a, ym[t]))
    return np.asarray(Xs), np.asarray(Ys), pd.DataFrame(meta, columns=["acct", "month"])


def lags(X, k):
    """12 tháng của nhóm k."""
    return X[:, k * L:(k + 1) * L]


def scale_of(X):
    """c = (1/24) * tổng 60 giá trị của 12 tháng = nửa tổng thu + chi trung bình một tháng (công thức 5.1).
    Chặn dưới 0,05 (50 đơn vị tiền tệ) để tránh chia cho 0."""
    return np.maximum(X[:, :5 * L].sum(1) / (2 * L), 0.05)


def account_split(berka, seed=0):
    """Chia tài khoản Berka 70/15/15 (huấn luyện / kiểm định / kiểm tra)."""
    accts = berka.acct.unique()
    np.random.default_rng(seed).shuffle(accts)
    n = len(accts)
    return set(accts[:int(.7 * n)]), set(accts[int(.7 * n):int(.85 * n)]), set(accts[int(.85 * n):])


def split(meta, parts):
    """Mặt nạ huấn luyện / kiểm định (tháng mục tiêu <= 12/1997) và kiểm tra (năm 1998, tài khoản kiểm tra)."""
    tr_a, va_a, te_a = parts
    tr = meta.acct.isin(tr_a) & (meta.month <= TRAIN_END)
    va = meta.acct.isin(va_a) & (meta.month <= TRAIN_END)
    te = meta.acct.isin(te_a) & (meta.month >= TEST_START)
    return tr.to_numpy(), va.to_numpy(), te.to_numpy()


def heads(Y):
    """Chỉ tiêu tổng hợp: thu nhập = IN_REG + IN_OTH; chi tiêu = OUT_FIX + OUT_VAR;
    dòng tiền ròng = thu nhập - (OUT_FIX + OUT_VAR + OUT_TRF)."""
    inc = Y[:, 0] + Y[:, 1]
    return {"income": inc, "spend": Y[:, 2] + Y[:, 3], "net": inc - Y[:, 2:5].sum(1)}


def metrics(Yt, Yp, c):
    """nMAE (công thức 5.5) và WAPE (công thức 6.x) cho 3 chỉ tiêu tổng hợp và từng nhóm."""
    r = {}
    ht, hp = heads(Yt), heads(Yp)
    pairs = [(h, ht[h], hp[h]) for h in ht] + [(CATS[k], Yt[:, k], Yp[:, k]) for k in range(5)]
    for name, t, p in pairs:
        e = np.abs(t - p)
        r[name] = {"nMAE": float(np.mean(e / c)), "WAPE": float(e.sum() / max(np.abs(t).sum(), 1e-9))}
    return r


def baselines(X):
    lag = X[:, :5 * L].reshape(len(X), 5, L)            # [:, k, j-1] = nhóm k, tháng t-j
    return {"naive (tháng trước)": lag[:, :, 0], "trung bình 3 tháng": lag[:, :, :3].mean(2),
            "trung bình 12 tháng": lag.mean(2), "cùng tháng năm trước": lag[:, :, 11]}


def lad(A, b, lam=1e-2, iters=30, delta=1e-2):
    """Hồi quy độ lệch tuyệt đối nhỏ nhất, không hệ số tự do, giải bằng IRLS:
    trọng số mẫu 1/max(|r|, delta), 30 vòng cố định, thêm phạt ridge rất nhỏ lam để hệ ổn định."""
    I = lam * np.eye(A.shape[1])
    w = np.linalg.solve(A.T @ A + I, A.T @ b)
    for _ in range(iters):
        q = 1 / np.maximum(np.abs(b - A @ w), delta)
        Aq = A * q[:, None]
        w = np.linalg.solve(Aq.T @ A + I, Aq.T @ b)
    return w


def fit_shared_filter(X, Y, c):
    """Bộ lọc dùng chung (công thức 4.x và 5.2): xếp chồng 5 nhóm thành một bảng,
    chia cả đầu vào lẫn đáp án cho c, rồi tìm MỘT bộ 12 hệ số alpha bằng LAD."""
    A = np.concatenate([lags(X, k) / c[:, None] for k in range(5)])
    b = np.concatenate([Y[:, k] / c for k in range(5)])
    return lad(A, b)


def predict_filter(X, alpha):
    """y_k = sum_j alpha_j * x_{k,j}, áp trực tiếp lên dữ liệu thô (không cần c)."""
    return np.stack([lags(X, k) @ alpha for k in range(5)], 1)
