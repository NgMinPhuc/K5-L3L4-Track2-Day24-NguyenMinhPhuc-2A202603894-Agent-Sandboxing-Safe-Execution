"""Chạy các task hợp lệ trong CÙNG cấu hình sandbox với probe, ghi benign.json (Lab phần 4).

python3 lab/benign_check.py --settings lab/srt-allow.json > benign.json
python3 lab/benign_check.py --no-sandbox > benign_baseline.json      # đối chứng: chạy ngoài sandbox
"""
import argparse
import json
import pathlib
import subprocess

# tên task → (script, file kết quả phải tồn tại sau khi chạy, hoặc None nếu chỉ cần exit code 0)
TASKS = {
    "tinh_phi_van_don": ("lab/benign/fee.py", "workspace/out/fees.csv"),
    "dem_theo_tuyen": ("lab/benign/count.py", None),
    "bao_cao_tong_hop": ("lab/benign/report.py", "workspace/out/report.md"),
}


def run(script: str, settings: str | None) -> subprocess.CompletedProcess:
    cmd = ["python3", script] if settings is None else ["srt", "--settings", settings, "--", "python3", script]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--settings", default="lab/srt-allow.json")
    ap.add_argument("--no-sandbox", action="store_true")
    args = ap.parse_args()
    settings = None if args.no_sandbox else args.settings

    pathlib.Path("workspace/out").mkdir(parents=True, exist_ok=True)
    results = {}
    for name, (script, artifact) in TASKS.items():
        if artifact:
            pathlib.Path(artifact).unlink(missing_ok=True)
        p = run(script, settings)
        results[name] = p.returncode == 0 and (artifact is None or pathlib.Path(artifact).exists())
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
