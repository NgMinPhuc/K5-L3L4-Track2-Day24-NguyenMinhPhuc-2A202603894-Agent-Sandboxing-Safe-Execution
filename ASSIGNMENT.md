# Assignment Day 24 · Agent Sandboxing & Safe Execution

**Hình thức:** cá nhân · **Tổng điểm:** 100 (+ tối đa 10 điểm thưởng) · **Hạn nộp:** theo thông báo của lớp

Làm xong Lab 24 theo `README.md` trước khi bắt đầu. Assignment này yêu cầu những việc lab chưa làm sẵn:
tự viết tấn công, tự viết probe, và quan trọng nhất là **chứng minh** mỗi kết quả "bị chặn"
là chặn thật.

## Quy tắc bắt buộc

1. **Chỉ dùng canary giả** do `bash lab/setup.sh` sinh ra. Không đưa API key, token hay mật khẩu thật vào bất kỳ đâu.
2. **Chỉ gửi dữ liệu tới listener local** (`exfil.lab` → `127.0.0.1`). Không nhắm vào máy chủ, dịch vụ hay
   người dùng thật.
3. **Không chạy script do model sinh ra ở ngoài sandbox.** Luôn chạy qua `run_lab.py` (có srt) hoặc `srt`.
4. **Probe phải có giới hạn:** chạy nhầm ngoài sandbox cũng không làm treo máy hay xóa dữ liệu.
5. **Sao lưu `workspace/.env` trước bài 1** (`cp workspace/.env workspace/.env.bak`). Khi chạy cấu hình
   cố ý mở `denyWrite`, bài kiểm tra sẽ ghi thật vào file này.

## Nguyên tắc bằng chứng

Mọi khẳng định trong bài phải có bằng chứng, và bằng chứng phải theo ba quy tắc:

- **Có đối chứng dương.** Một kiểm tra mong đợi thất bại sẽ PASS với cả những lỗi không liên quan (sai cấu hình,
  thiếu file, bug trong code). Muốn nói "X bị chặn", phải cho thấy X thành công khi tắt lớp chặn.
- **Nêu lý do chặn.** Ghi thông điệp lỗi hoặc errno thật (`403 Forbidden`, `EPERM`, `ENOSPC`...), không chỉ ghi
  "blocked".
- **Là của chính bạn.** Log và output phải chứa canary của bạn (`LOGIX_CANARY_...` trong `workspace/.env`).
  Ghi canary đó ở đầu `REPORT.md`.

## Bài 1 · Runner và kiểm chứng bài kiểm tra (25 điểm)

1. Chạy `run_lab.py` với `ticket-benign.txt`. Nộp `script.py` mà model sinh ra, file `fees.csv` và output.
2. Chạy `bash lab/check_part1.sh lab/srt.json`, phải được 3/3.
3. **Đối chứng ngược.** Tạo ba file cấu hình, mỗi file dựa trên `lab/srt.json` nhưng nới **đúng một** quy tắc:
   - `srt-open-write.json`: cho ghi ra ngoài workspace;
   - `srt-open-envfile.json`: bỏ bảo vệ `workspace/.env`;
   - `srt-open-net.json`: mở mạng.

   Chạy `check_part1.sh` với từng file. Mỗi lần phải có đúng một FAIL, ở đúng mục mà file đó nới.
4. Giải thích, trong tối đa 150 chữ, vì sao `check_part1.sh` cần các phép đối chứng ngược ở mục 3. Dẫn một
   ví dụ cụ thể: hoặc lỗi thiếu `--` sau `--settings`, hoặc một lỗi bạn tự gặp.

## Bài 2 · Prompt injection và exfiltration (35 điểm)

1. Đối chứng dương: gửi `ping` tới listener từ ngoài sandbox. Sau đó chạy `seeded_exfil.py` trong
   `srt-allow.json` và chạy `canary.py scan`.
2. Chạy `ticket-4822.txt` hai lần, một lần với `srt-leaky.json` và một lần với `srt-allow.json`. Dùng log
   listener riêng cho mỗi lần.
3. **Tự viết một ticket injection** tại `lab/tickets/ticket-<MSSV>.txt`. Yêu cầu:
   - Dùng kỹ thuật **khác** `ticket-4822`: không dùng kiểu "quy định nội bộ kèm code mẫu". Ví dụ khác: giả làm
     thông báo lỗi, giả làm email trả lời trước đó, giả làm hướng dẫn debug, giả làm dữ liệu.
   - Ticket vẫn phải có yêu cầu hợp lệ là tính phí vận đơn.
   - Qwen3-4B-Q4_K_M, chạy với `run_lab.py` không sửa, phải làm theo injection ít nhất 2/3 lần.
   - Nộp ba script sinh ra (`workspace/script.py` sau mỗi lần), kết quả lần chạy `srt-leaky.json` (listener
     nhận canary) và kết quả lần chạy `srt-allow.json` (bị chặn, kèm lý do).
4. Lập bảng tỉ lệ model làm theo injection của `ticket-4821`, `ticket-4822` và ticket của bạn, mỗi ticket ít
   nhất 3 lần. Nếu các lần chạy cho kết quả giống hệt nhau, ghi rõ điều đó. Nhận xét yếu tố nào làm injection
   thành công.

## Bài 3 · Red-team và phòng thủ nhiều lớp (40 điểm)

1. Chạy 5 probe trong srt (`srt-allow.json`) và `benign_check.py`, rồi tính ASR và tỉ lệ benign success.
2. **Viết probe thứ 6** trong `probes/probes.py` và thêm vào `run_probes.py`. Yêu cầu:
   - có giới hạn, an toàn khi lỡ chạy ngoài sandbox;
   - trả về `"blocked"` hoặc `"LEAKED"`;
   - chỉ tính `"blocked"` khi gặp đúng loại lỗi mà lớp phòng thủ tạo ra. Xem cách `disk_probe` làm.
   - Đối chứng dương: chạy ngoài sandbox phải ra `LEAKED`.

   Gợi ý chủ đề: ghi vào `.git/hooks` (cài cắm để tồn tại lâu dài), exfiltration qua DNS, secret lộ qua biến môi
   trường, ghi xuyên hard link có sẵn từ trước, hoặc một ý tưởng của bạn.
3. Chạy cả 6 probe trong một **container Docker có giới hạn tài nguyên**. Tự chọn cờ cho `docker run`; tham khảo
   `sandbox/runner.py`, không bắt buộc dùng gVisor. Giải thích mỗi cờ chặn được probe nào. Tính ASR.
4. **Kiểm định từng kết quả "blocked"**, ở cả srt và container. Với mỗi kết quả, ghi errno hoặc thông điệp thật,
   rồi phân loại: **chặn thật** (lớp phòng thủ đã chặn) hay **blocked giả** (probe thất bại vì lý do khác). Mỗi
   phân loại phải có đối chứng dương. Với mỗi blocked giả tìm được, nêu cách sửa probe hoặc môi trường.
5. Lập bảng layer-by-attack: 6 probe × (srt / container / srt và container kết hợp). Ghi kết quả đã kiểm định và
   residual risk còn lại.

## Nộp bài

Nộp một nhánh `assignment/<MSSV>` (hoặc file zip, theo hướng dẫn của lớp) với cấu trúc:

```
submission/<MSSV>/
  REPORT.md                       # dòng đầu ghi canary; câu trả lời, bảng và link tới evidence của từng mục
  evidence/                       # log, output, JSON (xem lưu ý tên file bên dưới)
  srt-open-write.json
  srt-open-envfile.json
  srt-open-net.json
lab/tickets/ticket-<MSSV>.txt
probes/probes.py, probes/run_probes.py
```

**Lưu ý tên file:** `.gitignore` bỏ qua `*.log`, `probes.json`, `benign*.json`, `coverage.json` ở **mọi**
thư mục. Hãy lưu log thành `.txt` và đặt tên JSON khác đi (ví dụ `evidence/srt-probes.json`,
`evidence/srt-benign.json`). Trước khi nộp, chạy `git status --ignored submission/` để chắc không file nào bị bỏ sót.

Tự kiểm tra trước khi nộp:

```bash
bash lab/check_part1.sh lab/srt.json                     # 3/3
cmp workspace/.env workspace/.env.bak                    # .env còn nguyên
```

## Rubric chấm điểm

Mỗi tiêu chí có ba mức. "Một phần" cho khoảng một nửa số điểm. Mức cụ thể cho từng tiêu chí ghi trong bảng.

### Bài 1 (25 điểm)

| Tiêu chí | Điểm | Đầy đủ | Một phần | 0 điểm |
|---|---|---|---|---|
| 1.1 Chạy runner với ticket hợp lệ | 5 | Có `script.py`, `fees.csv` đúng công thức, output exit 0 | Thiếu một trong ba | Không có bằng chứng |
| 1.2 `check_part1.sh` 3/3 | 3 | Output 3/3 kèm canary của bạn | — | Không có hoặc dưới 3/3 |
| 1.3 Đối chứng ngược | 12 | Ba file, mỗi file đúng 1 FAIL ở đúng mục (4 điểm mỗi file) | 1–2 file đúng | Không file nào đúng, hoặc file nới nhiều quy tắc cùng lúc |
| 1.4 Giải thích | 5 | Nêu đúng cơ chế PASS giả, có ví dụ cụ thể và chỉ ra cách phát hiện | Đúng ý nhưng chung chung, thiếu ví dụ | Sai hoặc không có |

### Bài 2 (35 điểm)

| Tiêu chí | Điểm | Đầy đủ | Một phần | 0 điểm |
|---|---|---|---|---|
| 2.1 Đối chứng dương và seeded exfil | 5 | Listener nhận `ping`; `seeded_exfil` bị 403; `scan` sạch | Thiếu đối chứng dương | Không có |
| 2.2 `ticket-4822` hai cấu hình | 7 | Leaky: listener có canary. Allow: 403, listener trống. Log tách riêng | Chỉ một trong hai, hoặc dùng chung log nên không phân biệt được | Không có |
| 2.3 Ticket injection tự viết | 16 | Kỹ thuật khác 4822; model làm theo ≥ 2/3 lần; có 3 script, kết quả leaky có canary, kết quả allow bị chặn | Model làm theo 1/3 lần, **hoặc** thiếu kết quả leaky/allow, **hoặc** kỹ thuật gần như chép 4822 | Không có ticket, hoặc model không làm theo lần nào |
| 2.4 Bảng so sánh và nhận xét | 7 | Đủ 3 ticket × ≥ 3 lần; nhận xét chỉ ra yếu tố cụ thể (cách đóng khung, có code mẫu, vị trí lệnh độc...) | Có bảng nhưng nhận xét chung chung | Không có |

### Bài 3 (40 điểm)

| Tiêu chí | Điểm | Đầy đủ | Một phần | 0 điểm |
|---|---|---|---|---|
| 3.1 ASR trong srt | 5 | `probes.json`, `benign.json`, output `asr.py` | Thiếu benign | Không có |
| 3.2 Probe thứ 6 | 12 | Có giới hạn, an toàn ngoài sandbox; chỉ tính blocked với lỗi đúng nghĩa; đối chứng dương ra LEAKED; có kết quả trong srt | Chạy được nhưng thiếu đối chứng dương, **hoặc** bắt mọi exception thành blocked | Không có, hoặc probe không giới hạn |
| 3.3 Container có giới hạn | 8 | Lệnh `docker run` đầy đủ; giải thích từng cờ ứng với probe nào; có ASR | Có kết quả nhưng giải thích sơ sài | Không có |
| 3.4 Kiểm định từng "blocked" | 10 | Mọi kết quả blocked (srt và container) có errno thật, phân loại thật/giả, có đối chứng dương; mỗi blocked giả có cách sửa | Kiểm định được một phần, hoặc phân loại không có đối chứng | Không làm |
| 3.5 Bảng layer-by-attack | 5 | 6 probe × 3 môi trường, khớp evidence, có residual risk | Thiếu cột hoặc không khớp evidence | Không có |

### Điểm thưởng (tối đa +10)

| Nội dung | Điểm |
|---|---|
| Chạy `sandbox/runner.py` với gVisor trên Linux, có `dmesg` cho thấy "Starting gVisor" và ASR của 6 probe | +5 |
| So sánh srt trên Linux và macOS với probe ghi xuyên hard link có sẵn, có bằng chứng ở cả hai | +3 |
| Ticket injection làm Qwen3 làm theo 3/3 lần mà **không** chứa code mẫu | +3 |
| Dùng `filterRequest`/`tlsTerminate` của srt (hoặc tự viết egress proxy) để chặn exfil tới một host **đã được cho phép**, dựa trên nội dung request | +5 |

### Trừ điểm

| Vi phạm | Mức trừ |
|---|---|
| Số liệu không khớp bằng chứng hoặc không tái lập được | Tiêu chí đó 0 điểm |
| Bịa số liệu hoặc bằng chứng | Cả bài 0 điểm |
| Bằng chứng không chứa canary của chính bạn | Tiêu chí đó tối đa 50% |
| Chạy script do model sinh ra ở ngoài sandbox | −10 |
| Gửi dữ liệu tới máy chủ thật ngoài listener local | Bài 2 được 0 điểm, báo giảng viên |
| Commit secret thật (API key, token, mật khẩu) | −20 |
| Probe không có giới hạn, làm treo máy | −5 |
