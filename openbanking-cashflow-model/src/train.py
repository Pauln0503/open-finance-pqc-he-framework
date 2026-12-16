"""Ước lượng mô hình được chọn (Mục 5.3) và xuất bộ hệ số alpha.

Ước lượng trên các mẫu có tháng mục tiêu <= 12/1997 của nhóm tài khoản huấn luyện + kiểm định Berka
(66 869 mẫu). Bộ lọc không có siêu tham số, nên nhóm kiểm định được gộp vào.

  python src/train.py   ->  models/alpha.json
"""
import json
import numpy as np
from common import MODELS, CATS, UNIT, L, load, build, scale_of, account_split, split, fit_shared_filter

berka, _ = load()
X, Y, meta = build(berka)
tr, va, te = split(meta, account_split(berka))
fit = tr | va
alpha = fit_shared_filter(X[fit], Y[fit], scale_of(X[fit]))

MODELS.mkdir(exist_ok=True)
json.dump({
    "model": "y_k = sum_{j=1..12} alpha_j * x_{k,j}, dùng chung cho 5 nhóm, không hệ số tự do",
    "alpha": [round(float(a), 6) for a in alpha],
    "alpha_index": [f"t-{j}" for j in range(1, L + 1)],
    "sum_alpha": round(float(alpha.sum()), 6),
    "groups": CATS,
    "input_unit": f"nghìn đơn vị tiền tệ (chia {UNIT:g})",
    "loss": "LAD (IRLS, 30 vòng, lam=0.01, delta=0.01), trên dữ liệu chia cho c",
    "n_samples": int(fit.sum()),
    "train_data": "Berka, tài khoản huấn luyện + kiểm định, tháng mục tiêu <= 1997-12",
}, open(MODELS / "alpha.json", "w"), indent=1, ensure_ascii=False)

print("alpha =", np.round(alpha, 4).tolist())
print(f"tổng = {alpha.sum():.4f}, số mẫu = {fit.sum()}")
