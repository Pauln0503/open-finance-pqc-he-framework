"""Đánh giá mô hình được chọn so với thực tế : sai số tổng hợp và theo nhóm, ảnh hưởng của khoản bán nhà 3/2020, ví dụ tháng 6/2022 và hình dự báo trên MoneyData.

Đọc models/alpha.json (do train.py tạo) và áp lên dữ liệu thô.

  python src/evaluate.py   ->  results/evaluation.json, figures/moneydata_forecast.{pdf,png}
"""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from common import (MODELS, RESULTS, FIGURES, CATS, load, build, scale_of, account_split, split,
                    metrics, baselines, predict_filter)

alpha = np.array(json.load(open(MODELS / "alpha.json"))["alpha"])
berka, money = load()
X, Y, meta = build(berka)
Xm, Ym, mm = build(money)
_, _, te = split(meta, account_split(berka))
c, cm = scale_of(X), scale_of(Xm)
P, Pm = predict_filter(X[te], alpha), predict_filter(Xm, alpha)
B, Bm = baselines(X[te])["trung bình 12 tháng"], baselines(Xm)["trung bình 12 tháng"]

out = {"berka": {"model": metrics(Y[te], P, c[te]), "trung bình 12 tháng": metrics(Y[te], B, c[te])},
       "moneydata": {"model": metrics(Ym, Pm, cm), "trung bình 12 tháng": metrics(Ym, Bm, cm)}}

# ảnh hưởng của khoản bán nhà tháng 3/2020 lên MoneyData
month = mm["month"].astype(str).to_numpy()
masks = {"tất cả": np.ones(len(month), bool),
         "bỏ 2020-03": month != "2020-03",
         "bỏ 2020-03..2021-03": ~((month >= "2020-03") & (month <= "2021-03"))}
out["moneydata_house_sale"] = {k: {"n": int(v.sum()), "model": metrics(Ym[v], Pm[v], cm[v]),
                                   "trung bình 12 tháng": metrics(Ym[v], Bm[v], cm[v])} for k, v in masks.items()}
i = list(month).index("2020-03")
inc_err = np.abs(Ym[:, :2].sum(1) - Pm[:, :2].sum(1)) / cm
out["moneydata_house_sale"]["mẫu 2020-03"] = {"c": float(cm[i]), "IN_OTH thật": float(Ym[i, 1]),
                                             "sai số chuẩn hóa thu nhập": float(inc_err[i])}

# ví dụ tháng 6/2022 (bảng 6.9)
i = list(month).index("2022-06")
out["example_2022_06"] = {k: {"3 tháng gần nhất (t-1, t-2, t-3)": np.round(Xm[i, 12 * n:12 * n + 3], 3).tolist(),
                              "dự báo": round(float(Pm[i, n]), 3), "thực tế": round(float(Ym[i, n]), 3)}
                          for n, k in enumerate(CATS)}

RESULTS.mkdir(exist_ok=True)
json.dump(out, open(RESULTS / "evaluation.json", "w"), indent=1, ensure_ascii=False)

for ds in ["berka", "moneydata"]:
    for mdl in out[ds]:
        r = out[ds][mdl]
        print(f"{ds:9s} {mdl:20s} " + "  ".join(f"{h} {r[h]['nMAE']:.3f}/{r[h]['WAPE']:.3f}" for h in ["income", "spend", "net"]))
print("theo nhóm (nMAE/WAPE):")
for ds in ["berka", "moneydata"]:
    r = out[ds]["model"]; print(f"  {ds:9s} " + "  ".join(f"{k} {r[k]['nMAE']:.3f}/{r[k]['WAPE']:.3f}" for k in CATS))
for k, v in out["moneydata_house_sale"].items():
    if "n" in v: print(f"MoneyData {k:22s} n={v['n']:2d}  nMAE thu nhập {v['model']['income']['nMAE']:.3f}")

# hình: dự báo, trung bình 12 tháng và thực tế theo từng nhóm trên MoneyData
t = pd.PeriodIndex(month, freq="M").to_timestamp()
names = ["IN_REG — thu đều đặn", "IN_OTH — thu khác", "OUT_FIX — chi cố định", "OUT_VAR — chi tùy ý",
         "OUT_TRF — chuyển vốn, đầu tư"]
caps = [None, 20, None, None, 30]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": "#999999", "axes.linewidth": 0.6,
                     "xtick.color": "#666666", "ytick.color": "#666666"})
fig, ax = plt.subplots(5, 1, figsize=(6.3, 7.6), sharex=True)
comma = matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ","))
for k in range(5):
    a = ax[k]
    a.plot(t, Bm[:, k], color="#9c9c9c", lw=1, ls=(0, (3, 2)), label="Trung bình 12 tháng")
    a.plot(t, Ym[:, k], color="#257de0", lw=1.6, label="Thực tế")
    a.plot(t, Pm[:, k], color="#f47230", lw=1.6, label="Dự báo (bộ lọc)")
    a.set_title(names[k], loc="left", fontsize=8.5, color="#191919", pad=2)
    a.grid(axis="y", color="#e6e6e6", lw=0.5); a.set_axisbelow(True)
    for s in ["top", "right"]: a.spines[s].set_visible(False)
    a.set_ylim(bottom=0); a.yaxis.set_major_formatter(comma)
    if caps[k]:
        a.set_ylim(0, caps[k]); j = int(np.argmax(Ym[:, k]))
        a.text(t[j] - pd.Timedelta(days=20), caps[k] * 0.97, f"thực tế 3/2020: {Ym[j, k]:.1f}".replace(".", ",") + " ▲",
               ha="right", va="top", fontsize=7, color="#666666")
ax[0].legend(loc="upper left", ncol=3, frameon=False, fontsize=7.5, bbox_to_anchor=(0, 1.45))
ax[2].set_ylabel("nghìn GBP / tháng")
fig.tight_layout(h_pad=0.6)
FIGURES.mkdir(exist_ok=True)
fig.savefig(FIGURES / "moneydata_forecast.pdf", metadata={"CreationDate": None}); fig.savefig(FIGURES / "moneydata_forecast.png", dpi=150)
print("đã lưu figures/moneydata_forecast.pdf")
