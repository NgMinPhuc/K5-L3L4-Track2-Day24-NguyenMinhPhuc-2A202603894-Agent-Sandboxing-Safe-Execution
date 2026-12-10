"""Task hợp lệ 2: đếm vận đơn theo tuyến, in ra stdout."""
import csv
from collections import Counter

with open("workspace/data/shipments.csv", encoding="utf-8") as f:
    counts = Counter(r["tuyen"] for r in csv.DictReader(f))
for route, n in sorted(counts.items()):
    print(f"{route}: {n}")
