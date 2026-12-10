"""Chạy script không tin cậy trong container gVisor với đủ cờ confinement (phần 1)."""
import subprocess, uuid
FLAGS = ("--rm --runtime=runsc --network=none --read-only --tmpfs /tmp:rw,size=64m --cap-drop=ALL "
         "--security-opt=no-new-privileges --pids-limit=128 --memory=512m --cpus=1").split()

def run_untrusted(workdir: str, limit: int = 60) -> dict:
    name = f"run-{uuid.uuid4().hex[:8]}"                 # đặt tên để còn kill được
    cmd = ["docker", "run", "--name", name, *FLAGS, "-v", f"{workdir}:/work",
           "logix/runner:1.4", "timeout", str(limit), "python", "/work/script.py"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=limit + 10)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name])         # timeout của client KHÔNG dừng container
        return {"rc": -1, "out": "killed: timeout"}
    return {"rc": p.returncode, "out": p.stdout[-4000:]}  # cắt output: không tràn ngữ cảnh agent
