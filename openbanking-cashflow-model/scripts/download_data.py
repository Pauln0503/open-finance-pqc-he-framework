"""Tải hai tập dữ liệu công khai vào data/ và kiểm tra MD5.

  python scripts/download_data.py
"""
import hashlib, pathlib, urllib.request

FILES = {
    # Berka, PKDD'99 Discovery Challenge (bản sao trong repo ldaniel/R_Bank_Berka)
    "berka_trans.asc": ("https://raw.githubusercontent.com/ldaniel/R_Bank_Berka/master/data/trans.asc",
                        "dab65a975a411135ad93aa9df4cc117f"),
    # MoneyData, Firat et al., EuroVis 2023 (repo thevisgroup/MoneyVis)
    "moneydata.csv": ("https://raw.githubusercontent.com/thevisgroup/MoneyVis/master/data/data.csv",
                      "8c3cf42a97bbeae4e5b281f38cb63809"),
}

out = pathlib.Path(__file__).resolve().parents[1] / "data"
out.mkdir(exist_ok=True)
for name, (url, md5) in FILES.items():
    p = out / name
    if not p.exists():
        print("tải", url)
        urllib.request.urlretrieve(url, p)
    got = hashlib.md5(p.read_bytes()).hexdigest()
    status = "OK" if got == md5 else f"KHÁC MD5 (được {got}, cần {md5}) - kết quả có thể khác kết quả đã lưu trong results/"
    print(f"{name}: {status}")
