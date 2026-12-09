# Tái lập bài nộp trên Windows

Chạy PowerShell từ gốc repo. Bài đo bằng Python 3.13.0; dự án cho phép 3.11–3.13.

```powershell
py -3.13 -m venv .venv
.venv/Scripts/python.exe -m pip install --require-hashes -r requirements.lock
$env:PYTHONUTF8 = '1'
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
```

Trên Windows, bộ sinh tác vụ tạm mặc định CRLF nhưng chỉ mục phát hành dùng LF. Cấu hình môi trường riêng dưới đây đặt mặc định ghi văn bản LF cho `Path.write_text`. Không thay bất kỳ tệp lab đóng băng nào. Linux không cần bước này. Tệp sitecustomize nằm trong .venv, không commit.

```powershell
.venv/Scripts/python.exe -c "from pathlib import Path; Path('.venv/Lib/site-packages/sitecustomize.py').write_text('from pathlib import Path\nPath.write_text.__defaults__ = (None, None, chr(10))\n', encoding='utf-8', newline='\n')"
$env:TEMP = "$PWD/.work/tmp"
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force $env:TEMP | Out-Null
```

Nếu chạy dưới tài khoản sandbox khác chủ repo, giới hạn safe.directory đúng checkout hiện tại, chỉ trong phiên shell:

```powershell
$env:GIT_CONFIG_COUNT = '1'
$env:GIT_CONFIG_KEY_0 = 'safe.directory'
$env:GIT_CONFIG_VALUE_0 = (Get-Location).Path.Replace('\', '/')
```

Kiểm tra bằng chứng hiện có:

```powershell
.venv/Scripts/python.exe run.py preflight
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe run.py prereg verify
.venv/Scripts/python.exe run.py gate
# Gate trả 1 (REJECT) là kết quả hợp lệ dự kiến.
.venv/Scripts/python.exe run.py submit-check
.venv/Scripts/python.exe evaluate.py
```

Kỳ vọng: 74 tests pass; D công khai 85/85; rule_violations rỗng; ACTIVE=v0. Điểm cuối và 15 điểm R10 do giảng viên quyết định. Không chạy `val --version v0` vì sẽ ghi đè trace ghép cặp. Các thử nghiệm thêm dùng workspace riêng.

S6 dùng bản sao `.work/s6-lab`, chạy ba lần `tools/eval_split.py --split val --config candidates/v1`, ghi trace riêng. Bằng chứng xuất ở `results/stretch/s6/`; ledger stretch tách khỏi core. S6 kiểm tra tính lặp lại của mock, không thay thế held-out hoặc kiểm chứng LLM live.
