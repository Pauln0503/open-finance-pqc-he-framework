"""Tải hai tập dữ liệu công khai vào data/ và kiểm tra MD5.

URL được ghim vào một commit cố định của repo nguồn, nên nội dung tải về không đổi theo thời gian.
Nếu MD5 không khớp, script xóa tệp vừa tải và dừng với mã lỗi 1, để run_all.sh không chạy tiếp.

  python scripts/download_data.py
"""
import hashlib, pathlib, sys, urllib.request

FILES = {
    # Berka, PKDD'99 Discovery Challenge (bản sao trong repo ldaniel/R_Bank_Berka)
    "berka_trans.asc": ("https://raw.githubusercontent.com/ldaniel/R_Bank_Berka/"
                        "06f32ce72b1df85eeff8556e0d9878f126c0e82f/data/trans.asc",
                        "dab65a975a411135ad93aa9df4cc117f"),
    # MoneyData, Firat et al., EuroVis 2023 (repo thevisgroup/MoneyVis)
    "moneydata.csv": ("https://raw.githubusercontent.com/thevisgroup/MoneyVis/"
                      "9fdd14e397ea309f0f52c5ff9d0a99c7ab4ff124/data/data.csv",
                      "8c3cf42a97bbeae4e5b281f38cb63809"),
}

out = pathlib.Path(__file__).resolve().parents[1] / "data"
out.mkdir(exist_ok=True)
failed = []
for name, (url, md5) in FILES.items():
    p = out / name
    if not p.exists():
        print("tải", url)
        urllib.request.urlretrieve(url, p)
    got = hashlib.md5(p.read_bytes()).hexdigest()
    if got == md5:
        print(f"{name}: OK")
    else:
        print(f"{name}: SAI MD5 (được {got}, cần {md5}) - đã xóa tệp", file=sys.stderr)
        p.unlink()
        failed.append(name)
if failed:
    sys.exit(1)
