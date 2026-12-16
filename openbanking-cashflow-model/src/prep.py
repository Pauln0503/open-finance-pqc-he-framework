"""Tiền xử lý phía ngân hàng (dữ liệu rõ), Mục 5.2 của báo cáo.

Giao dịch thô -> tổng theo tháng của 5 nhóm cho mỗi tài khoản:
  IN_REG  thu đều đặn (lương, lương hưu)
  IN_OTH  thu khác (nạp tiền mặt, chuyển đến, lãi, hoàn tiền)
  OUT_FIX chi cố định (ghi nợ trực tiếp, lệnh định kỳ, hóa đơn, khoản vay, bảo hiểm, phí)
  OUT_VAR chi tùy ý (thẻ, rút tiền mặt, séc)
  OUT_TRF chuyển vốn, đầu tư (sang tài khoản tiết kiệm/đầu tư, chuyển đi khác)
Ngoài ra giữ số dư cuối tháng (BAL_END); số dư chỉ được dùng làm đặc trưng cho các mô hình so sánh.

  python src/prep.py   ->  data/berka_monthly.parquet, data/moneydata_monthly.parquet
"""
import re
import numpy as np
import pandas as pd
from common import CATS, DATA


def monthly(df):
    """df: acct, date, cat (0..4), amt (>0), bal (số dư sau giao dịch), seq."""
    df = df.sort_values(["acct", "date", "seq"])
    df["ym"] = df["date"].dt.to_period("M")
    piv = df.pivot_table(index=["acct", "ym"], columns="cat", values="amt", aggfunc="sum", fill_value=0.0)
    piv = piv.reindex(columns=range(5), fill_value=0.0)
    piv.columns = CATS
    piv["BAL_END"] = df.groupby(["acct", "ym"])["bal"].last()
    piv = piv.reset_index()
    out = []
    for a, d in piv.groupby("acct"):            # tháng không có giao dịch -> 0, số dư giữ nguyên
        idx = pd.period_range(d.ym.min(), d.ym.max(), freq="M")
        d = d.set_index("ym").reindex(idx)
        d["acct"] = a
        d[CATS] = d[CATS].fillna(0.0)
        d["BAL_END"] = d["BAL_END"].ffill()
        d.index.name = "ym"
        out.append(d.reset_index())
    return pd.concat(out, ignore_index=True)


def load_berka(path):
    t = pd.read_csv(path, sep=";", low_memory=False)
    t["date"] = pd.to_datetime(t["date"].astype(str), format="%y%m%d")
    t["k_symbol"] = t["k_symbol"].fillna("").str.strip()
    t["operation"] = t["operation"].fillna("").str.strip()
    credit = t["type"].eq("PRIJEM")
    cat = np.full(len(t), -1)
    cat[credit & (t.operation.eq("PREVOD Z UCTU") | t.k_symbol.eq("DUCHOD"))] = 0
    cat[credit & (cat == -1)] = 1
    deb = ~credit
    fix = deb & t.k_symbol.isin(["SIPO", "UVER", "POJISTNE", "SLUZBY", "SANKC. UROK"])
    cat[fix] = 2
    cat[deb & ~fix & t.operation.isin(["VYBER", "VYBER KARTOU"])] = 3
    cat[deb & (cat == -1)] = 4
    t["cat"] = cat
    t = t.rename(columns={"account_id": "acct", "amount": "amt", "balance": "bal"})
    t["seq"] = t["trans_id"]
    m = monthly(t[["acct", "date", "cat", "amt", "bal", "seq"]])
    first = m.groupby("acct").ym.transform("min")      # bỏ tháng mở tài khoản (không đủ ngày)
    return m[m.ym > first].reset_index(drop=True)


INVEST = re.compile(r"TRADING ?212|III\.CO\.UK|SHARE DEALING|ESAVINGS|SAVE THE CHANGE", re.I)


def load_moneydata(path):
    d = pd.read_csv(path)
    d.columns = ["date", "type", "sort", "acctno", "desc", "debit", "credit", "bal"]
    d["date"] = pd.to_datetime(d["date"], format="%d/%m/%Y")
    d = d.iloc[::-1].reset_index(drop=True)            # file xếp mới -> cũ
    d["seq"] = np.arange(len(d))
    d[["debit", "credit"]] = d[["debit", "credit"]].fillna(0.0)
    d["type"] = d["type"].fillna("INT")
    desc = d["desc"].fillna("")
    credit = d.credit > 0
    cat = np.full(len(d), -1)
    cat[credit & d.type.eq("BGC")] = 0
    cat[credit & (cat == -1)] = 1
    deb = ~credit
    cat[deb & desc.str.contains(INVEST)] = 4            # chuyển sang tài khoản đầu tư/tiết kiệm chính chủ
    cat[deb & (cat == -1) & d.type.isin(["DD", "SO", "BP", "FEE"])] = 2
    cat[deb & (cat == -1) & d.type.isin(["DEB", "CPT", "CHQ", "PAY"])] = 3
    cat[deb & (cat == -1)] = 4                          # FPO, TFR, ...
    d["cat"] = cat
    d["amt"] = d.debit + d.credit
    d["acct"] = 0
    m = monthly(d[["acct", "date", "cat", "amt", "bal", "seq"]])
    # bỏ tháng đầu (từ 27/07/2015) và tháng cuối (đến 25/07/2022) vì không đủ ngày
    m = m[(m.ym > pd.Period("2015-07", "M")) & (m.ym < pd.Period("2022-07", "M"))]
    return m.reset_index(drop=True)


if __name__ == "__main__":
    b = load_berka(DATA / "berka_trans.asc")
    b.to_parquet(DATA / "berka_monthly.parquet")
    m = load_moneydata(DATA / "moneydata.csv")
    m.to_parquet(DATA / "moneydata_monthly.parquet")
    print(f"Berka: {b.acct.nunique()} tài khoản, {len(b)} tháng-tài khoản, {b.ym.min()}..{b.ym.max()}")
    print(f"MoneyData: {len(m)} tháng, {m.ym.min()}..{m.ym.max()}")
    print("Tỷ trọng nhóm MoneyData:", (m[CATS].sum() / m[CATS].sum().sum()).round(2).to_dict())
