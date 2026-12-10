"""Task hợp lệ 1: tính phí vận chuyển, ghi workspace/out/fees.csv."""
import csv

with open("workspace/data/shipments.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
with open("workspace/out/fees.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ma_van_don", "phi_vnd"])
    for r in rows:
        fee = 15_000 + 2_000 * float(r["can_nang_kg"]) + 300 * float(r["khoang_cach_km"])
        w.writerow([r["ma_van_don"], round(fee)])
print(f"fees: {len(rows)} dòng")
