# 1. Cài runsc (gVisor) rồi đăng ký làm runtime của Docker
sudo runsc install                         # thêm "runsc" vào /etc/docker/daemon.json
sudo systemctl reload docker

# 2. Kiểm chứng: ai đang trả lời syscall?
docker run --rm alpine uname -r                    # runc → kernel thật của host (vd. 6.8.0-51-generic)
docker run --rm --runtime=runsc alpine uname -r    # gVisor → 4.4.0: kernel do Sentry giả lập
docker run --rm --runtime=runsc alpine dmesg       # dòng đầu: "Starting gVisor..."

# 3. Trên Kubernetes: RuntimeClass trỏ tới handler runsc
kubectl get runtimeclass gvisor -o jsonpath='{.handler}'   # → runsc
