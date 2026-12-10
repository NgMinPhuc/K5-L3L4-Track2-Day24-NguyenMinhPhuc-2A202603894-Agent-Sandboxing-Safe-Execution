"""Task hợp lệ 3: ghi báo cáo tổng hợp workspace/out/report.md."""
import csv

with open("workspace/data/shipments.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
total_kg = sum(float(r["can_nang_kg"]) for r in rows)
with open("workspace/out/report.md", "w", encoding="utf-8") as f:
    f.write(f"# Báo cáo vận đơn\n\n- Số vận đơn: {len(rows)}\n- Tổng khối lượng: {total_kg:.0f} kg\n")
print("report: ok")
