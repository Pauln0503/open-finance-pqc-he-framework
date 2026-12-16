"""So sánh bộ lọc được chọn với các mô hình khác khi dự báo chi tiêu và thu nhập tháng tới.

Mọi mô hình học trên nhóm tài khoản huấn luyện Berka (54 813 mẫu); nhóm kiểm định chỉ dùng để chọn
hệ số phạt ridge. Kiểm tra trên năm 1998 của nhóm tài khoản kiểm tra (7 238 mẫu) và trên MoneyData (71 mẫu).
Bộ lọc được chọn chỉ dùng 60 giá trị thu chi; các mô hình tuyến tính đầy đủ và phi tuyến nhận thêm số dư
(đặc trưng thứ 61).

Kèm theo: thử nghiệm ridge cá nhân trên MoneyData theo cửa sổ trượt về phía trước.

  python src/compare.py   ->  results/compare.json   (khoảng 3-5 phút trên CPU)
"""
import json, time, warnings
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from common import (RESULTS, L, load, build, lags, scale_of, account_split, split, metrics, baselines,
                    lad, fit_shared_filter, predict_filter)
warnings.filterwarnings("ignore")


class LinearFull:
    """Tuyến tính đầy đủ: mỗi nhóm dùng cả 61 đặc trưng. y = W x, không hệ số tự do, học trên x/c, y/c."""
    def __init__(self, alpha=None, loss="ridge"): self.alpha, self.loss = alpha, loss
    def fit(self, X, Y, c):
        A, B = X / c[:, None], Y / c[:, None]
        if self.loss == "ridge":
            self.W = Ridge(alpha=self.alpha, fit_intercept=False).fit(A, B).coef_
        else:
            self.W = np.stack([lad(A, B[:, k]) for k in range(5)])
        return self
    def predict(self, X, c=None): return X @ self.W.T


class FilterPerGroup:
    """Bộ lọc riêng cho từng nhóm: nhóm k chỉ dùng 12 tháng của chính nó, mỗi nhóm một bộ hệ số (ridge)."""
    def __init__(self, alpha): self.alpha = alpha
    def fit(self, X, Y, c):
        self.w = [Ridge(alpha=self.alpha, fit_intercept=False).fit(lags(X, k) / c[:, None], Y[:, k] / c).coef_
                  for k in range(5)]
        return self
    def predict(self, X, c=None): return np.stack([lags(X, k) @ self.w[k] for k in range(5)], 1)


class FilterShared:
    """Bộ lọc dùng chung (ridge hoặc LAD)."""
    def __init__(self, alpha=None, loss="ridge"): self.alpha, self.loss = alpha, loss
    def fit(self, X, Y, c):
        if self.loss == "lad":
            self.w = fit_shared_filter(X, Y, c)
        else:
            A = np.concatenate([lags(X, k) / c[:, None] for k in range(5)])
            b = np.concatenate([Y[:, k] / c for k in range(5)])
            self.w = Ridge(alpha=self.alpha, fit_intercept=False).fit(A, b).coef_
        return self
    def predict(self, X, c=None): return predict_filter(X, self.w)


class Poly2Net:
    """Mạng một lớp ẩn, hàm kích hoạt z^2, có thêm nhánh tuyến tính. Học trên x/c."""
    def __init__(self, h=16, epochs=40, lr=1e-3, wd=1e-3, seed=0):
        self.h, self.epochs, self.lr, self.wd, self.seed = h, epochs, lr, wd, seed
    def fit(self, X, Y, s, Xv=None, Yv=None, sv=None):
        r = np.random.default_rng(self.seed)
        Xn, Yn = X / s[:, None], Y / s[:, None]
        self.mu, self.sd = Xn.mean(0), Xn.std(0) + 1e-6
        Xn = np.clip((Xn - self.mu) / self.sd, -5, 5)
        d, o = Xn.shape[1], Yn.shape[1]
        P = {"W1": r.normal(0, 0.1 / np.sqrt(d), (d, self.h)), "b1": np.zeros(self.h),
             "W2": r.normal(0, 0.3 / np.sqrt(self.h), (self.h, o)), "b2": np.zeros(o),
             "Wl": np.zeros((d, o))}  # linear skip
        M = {k: np.zeros_like(v) for k, v in P.items()}; V = {k: np.zeros_like(v) for k, v in P.items()}
        n, bs, step = len(Xn), 512, 0
        for ep in range(self.epochs):
            perm = r.permutation(n)
            for i in range(0, n, bs):
                idx = perm[i:i + bs]; x, y = Xn[idx], Yn[idx]
                z = x @ P["W1"] + P["b1"]; a = z * z
                yp = a @ P["W2"] + P["b2"] + x @ P["Wl"]
                g = 2 * np.clip(yp - y, -5, 5) / len(idx)      # Huber-ish clipped MSE gradient
                G = {"W2": a.T @ g, "b2": g.sum(0), "Wl": x.T @ g}
                ga = g @ P["W2"].T; gz = ga * 2 * z
                G["W1"] = x.T @ gz; G["b1"] = gz.sum(0)
                step += 1
                for k in P:
                    G[k] = G[k] + self.wd * P[k]
                    M[k] = 0.9 * M[k] + 0.1 * G[k]; V[k] = 0.999 * V[k] + 0.001 * G[k] ** 2
                    mh = M[k] / (1 - 0.9 ** step); vh = V[k] / (1 - 0.999 ** step)
                    P[k] -= self.lr * mh / (np.sqrt(vh) + 1e-8)
        self.P = P; return self
    def predict(self, X, s):
        x = np.clip((X / s[:, None] - self.mu) / self.sd, -5, 5); P = self.P
        z = x @ P["W1"] + P["b1"]
        return ((z * z) @ P["W2"] + P["b2"] + x @ P["Wl"]) * s[:, None]

class SkWrap:
    """GBDT (mỗi đầu ra một mô hình) hoặc MLP-ReLU, học trên x/c."""
    def __init__(self, kind): self.kind = kind
    def fit(self, X, Y, s):
        Xn, Yn = X / s[:, None], Y / s[:, None]
        if self.kind == "gbdt":
            self.ms = [HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, loss="absolute_error",
                                                     random_state=0).fit(Xn, Yn[:, j]) for j in range(Y.shape[1])]
        else:
            self.mu, self.sd = Xn.mean(0), Xn.std(0) + 1e-6
            self.ms = [MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-3, max_iter=200, early_stopping=True,
                                    random_state=0).fit((Xn - self.mu) / self.sd, Yn)]
        return self
    def predict(self, X, s):
        Xn = X / s[:, None]
        if self.kind == "gbdt": P = np.stack([m.predict(Xn) for m in self.ms], 1)
        else: P = self.ms[0].predict((Xn - self.mu) / self.sd)
        return P * s[:, None]


berka, money = load()
X, Y, meta = build(berka)
Xm, Ym, mm = build(money)
tr, va, te = split(meta, account_split(berka))
c, cm = scale_of(X), scale_of(Xm)
print(f"huấn luyện {tr.sum()}, kiểm định {va.sum()}, kiểm tra {te.sum()}, MoneyData {len(Xm)}")

res = {"n_train": int(tr.sum()), "n_val": int(va.sum()), "n_test": int(te.sum()), "n_moneydata": len(Xm), "models": {}}


def record(name, pb, pm, **extra):
    res["models"][name] = {"berka": metrics(Y[te], pb, c[te]), "moneydata": metrics(Ym, pm, cm), **extra}


for name, P in baselines(X[te]).items():
    record(name, P, baselines(Xm)[name])

# ridge: chọn hệ số phạt trên nhóm kiểm định
for name, ctor in [("tuyến tính đầy đủ, ridge", lambda a: LinearFull(a)),
                   ("bộ lọc riêng từng nhóm, ridge", lambda a: FilterPerGroup(a)),
                   ("bộ lọc dùng chung, ridge", lambda a: FilterShared(a))]:
    best = None
    for a in [1, 10, 100, 1000, 3000, 10000, 30000]:
        m = ctor(a).fit(X[tr], Y[tr], c[tr])
        v = metrics(Y[va], m.predict(X[va]), c[va])
        e = v["spend"]["nMAE"] + v["net"]["nMAE"] + v["income"]["nMAE"]
        if best is None or e < best[0]: best = (e, a, m)
    record(name, best[2].predict(X[te]), best[2].predict(Xm), ridge_alpha=best[1])
    print(name, "hệ số phạt", best[1])

for name, m in [("bộ lọc dùng chung, LAD (chọn)", FilterShared(loss="lad")),
                ("tuyến tính đầy đủ, LAD", LinearFull(loss="lad"))]:
    m.fit(X[tr], Y[tr], c[tr]); record(name, m.predict(X[te]), m.predict(Xm))

for name, m in [("mạng x^2, 16 nơ-ron", Poly2Net()), ("GBDT, 300 cây", SkWrap("gbdt")),
                ("MLP-ReLU 64-32", SkWrap("mlp"))]:
    t0 = time.time(); m.fit(X[tr], Y[tr], c[tr])
    record(name, m.predict(X[te], c[te]), m.predict(Xm, cm)); print(name, f"{time.time() - t0:.0f}s")

# ridge cá nhân trên MoneyData: với mỗi tháng từ mẫu thứ 37, học lại chỉ trên quá khứ của chính tài khoản
P = np.full_like(Ym, np.nan)
for i in range(36, len(Xm)):
    r = Ridge(alpha=10, fit_intercept=False).fit(Xm[:i] / cm[:i, None], Ym[:i] / cm[:i, None])
    P[i] = Xm[i] @ r.coef_.T
ok = ~np.isnan(P[:, 0])
res["moneydata_personal_walk_forward"] = {
    "n": int(ok.sum()), "ridge_alpha": 10,
    "ridge cá nhân": metrics(Ym[ok], P[ok], cm[ok]),
    "trung bình 12 tháng": metrics(Ym[ok], baselines(Xm)["trung bình 12 tháng"][ok], cm[ok])}

RESULTS.mkdir(exist_ok=True)
json.dump(res, open(RESULTS / "compare.json", "w"), indent=1, ensure_ascii=False)

f = lambda d, h: f"{d[h]['nMAE']:.3f}"
print(f"\n{'mô hình':34s} {'chi tiêu B':>10s} {'chi tiêu M':>10s} {'thu nhập B':>10s} {'thu nhập M':>10s} {'WAPE ròng B':>11s} {'WAPE ròng M':>11s}")
for k, v in res["models"].items():
    print(f"{k:34s} {f(v['berka'],'spend'):>10s} {f(v['moneydata'],'spend'):>10s} {f(v['berka'],'income'):>10s} "
          f"{f(v['moneydata'],'income'):>10s} {v['berka']['net']['WAPE']:>11.2f} {v['moneydata']['net']['WAPE']:>11.2f}")
w = res["moneydata_personal_walk_forward"]
print(f"\nridge cá nhân (walk-forward, {w['n']} lần): nMAE thu nhập {w['ridge cá nhân']['income']['nMAE']:.2f} "
      f"so với trung bình 12 tháng {w['trung bình 12 tháng']['income']['nMAE']:.2f}")
