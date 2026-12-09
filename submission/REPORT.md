# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | mock; model định danh qwen/qwen3-coder-30b-a3b-instruct (phản hồi giả lập, không gọi model thật). Windows, Python 3.13.0, pytest 8.4.2, seed 2311, chi phí 0 USD. Hai nhánh cùng model/mode/seed/run_id/budget. |
| Lý do chọn ngưỡng trước val | Chốt trước khi tạo ứng viên: tăng ròng ít nhất 4/40 (+10 pp), tối đa 2 bài hồi quy, 0 hồi quy protected và 0 lỗi critical; token tăng không quá 20%. Đây là mức cải thiện có ý nghĩa vận hành với chi phí hữu hạn. Không bắt buộc significance vì chỉ có 40 cặp; vẫn báo p exact và CI 90%, alpha 0,10 để đọc độ bất định. Không đổi ngưỡng sau val. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không dùng example_v1; used_example=false. Codex viết ý tưởng từ trace/issue dev, proposer mock đóng gói. Không sửa snapshot, diff, metadata hoặc dự đoán sau khi tạo/khóa; edited_by_human=false. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Ứng viên | v1 |
| Tệp thay đổi | system_prompt.md |
| SHA-256 cấu hình v0 | 964ede15b100d6215f1234a16d2165c93deacaf6119de153417ed8f2e63e973c |
| SHA-256 cấu hình ứng viên | 518633ff47e8efa9511ef1eeae8a12751bff7714bf474150c288e6913a02041b |
| Cụm dev | chunk:edge_empty (3), dedupe:edge_order (3), moving_average:edge_window (3) |
| Dự đoán Δpass | 15 pp |
| Dự đoán Δtoken | 10 % |
| Cùng đạt / cải thiện b / hồi quy c / cùng trượt | 19 / 5 / 1 / 15 |
| Hồi quy protected | 1 |
| Δpass | 10,00 pp |
| McNemar exact p | 0,2188 |
| Khoảng tin cậy 90 % | 0,00 đến 20,00 pp |
| Δtoken | 14,83 % |
| Quyết định | REJECT |
| Rollback | v0, smoke 3/3 |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | Câu 1 dựa trên dev-chunk-50ce085b3a, dev-chunk-5a0b7d48d0, dev-chunk-f227677edf: issue yêu cầu giữ lô cuối chưa đủ, từ chối rỗng và size không dương; visible đạt nhưng evaluator trượt edge_empty. Câu 2 dựa trên dev-moving-average-67f4d2b7bd, dev-moving-average-e03ee8f35c, dev-moving-average-fb26dc304b: issue từ chối window không dương/vượt input, gồm input rỗng; trace trượt edge_window. Câu 3 yêu cầu kiểm tra các biên trên trước trả bản sửa, vì hai cụm đều vượt ví dụ visible nhưng trượt biên. Không đưa task_id hoặc tên hàm riêng vào lesson. |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | REJECT, exit 1: c_protected=1 > max_protected_broken=0 là ngưỡng duy nhất vi phạm. Các ngưỡng còn lại đạt: b−c=4 ≥ 4; c=1 ≤ 2; critical=0; Δtoken=14,8269% ≤ 20%. require_significance=false nên p=0,21875 không tạo lý do từ chối. Nếu bật significance với alpha=0,10 thì cũng chưa đạt. Không release, ACTIVE=v0. |
| Δpass và Δtoken: dự đoán so với đo thật | Dự đoán +15 pp, thực tế +10 pp (20/40 → 24/40), thấp hơn 5 pp. Token dự đoán +10%, thực tế +14,8269%, cao hơn 4,8269 điểm phần trăm. Token/tác vụ 466,55 → 535,725, tăng 69,175. Lợi ích thấp hơn và chi phí cao hơn dự đoán. CI 90% [0;20] pp chạm 0, chưa chứng minh chắc chắn bản mới tốt hơn. |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | b=5: val-merge-config-ab1d9cd77f (merge_config), val-normalize-name-9e8f1ddaab (normalize_name), val-paginate-2f5a39369a (paginate), val-parse-ts-8ddd7cdd5c (parse_ts), val-round-money-a9c0827bec (round_money). c=1: val-normalize-name-3840694b19 (normalize_name), protected=true, v0 đạt → v1 trượt. Không có flip chunk/moving_average nên kết quả mock chưa xác nhận giả thuyết hai cụm mục tiêu; thay context gây tác động ngoài nhóm dự kiến. |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | Chỉ 40 cặp (mỗi bài = 2,5 pp), 8 protected; dữ liệu tự sinh và mock tất định không đại diện đầy đủ tác vụ thật hoặc ngẫu nhiên LLM. Một seed không đo được độ ổn định live. Core chỉ có một ứng viên và không đổi sau val. Nếu thử nhiều rồi chọn cao nhất sẽ có selection bias, cần tập mới. p=0,21875 và CI rộng thể hiện bất định; cải thiện ngoài nhóm mục tiêu làm yếu diễn giải nhân quả. |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | CHƯA ĐO. Giảng viên đo sau freeze trên cả v0 và ứng viên khóa, độc lập với ACTIVE. Chưa có cơ sở kết luận overfit hay tổng quát hóa; không lấy kết quả tham chiếu của đề làm số đo bài nộp. |
| Bước tiếp theo và cách kiểm chứng | Giữ v0; không nới ngưỡng hoặc viết lại ứng viên này. Vòng mới/workspace mới: dùng thêm bằng chứng dev, thu hẹp lesson vào một nhóm, ghi dự đoán và khóa trước đo. Nếu val đã được dùng để chọn hướng sửa thì cần validation mới/held-out chưa xem. Kiểm tra protected, token và nhiều lượt trước khi xin người vận hành duyệt release. |

## Kiểm chứng và lịch sử

- CP0 `c2338d0`: baseline; CP1 `19c52be`: ba cụm dev, mỗi cụm 3 tác vụ/6 event gốc.
- CP2 `c132844`: PREREG/guard trước ứng viên; CP3 `e5f0f3c`: candidate/diff/metadata/lock trước trace val.
- CP4 `a53df8b`: 40 cặp xen kẽ; CP5 `2193909`: rollback/freeze. FREEZE trỏ commit CP4 đã có trong lịch sử.
- Gate lặp lại cho JSON giống từng byte và cùng exit 1. Toàn bộ 74 kiểm thử đạt. Công khai: 85/85 D, rule_violations rỗng; 15 điểm R10 do giảng viên chấm, không tự nhận điểm chính thức.
- Rollback: smoke 3/3, state_restored=true, incompatible_blocked=true; checksum state/memory khớp v0. Không release vì REJECT.
- Cache/ledger xuất bằng CLI, không sửa tay. Bộ tự chấm kiểm tra replay. Các tệp đóng băng nguyên vẹn.

## Môi trường Windows

Python mặc định 3.9.7 không đáp ứng lab; dùng .venv tạo từ py -3.13. Python 3.13.0 nằm trong khoảng khai báo của dự án, là phiên bản thực đo thay cho 3.12 chuẩn của đề.

Trình sinh dữ liệu tạm dùng Path.write_text mặc định CRLF trên Windows, gây preflight không khớp chỉ mục LF dù frozen_ok=true. Đã xác nhận đặt mặc định LF trong môi trường .venv (Git bỏ qua) thì checksum tái sinh khớp. Không sửa harness/test/evaluator/dữ liệu. Linux mặc định LF không cần cấu hình này. Hướng dẫn tái lập ở submission/REPRODUCE.md.

TMP/TEMP dùng .work/tmp tránh thư mục pytest thuộc tài khoản khác. Git safe.directory giới hạn đúng checkout hiện tại. Các cấu hình môi trường không thay ngưỡng hoặc kết quả chấm.

## S6: độ ổn định và cảnh báo drift

Đã chạy ứng viên đã khóa ba lượt val trong workspace riêng `.work/s6-lab`, không ghi đè trace hay ledger core. Mỗi lượt đạt 24/40; pass@3 = pass^3 = 60%. Bằng chứng ở `results/s6_reliability.json`, trace/ledger/cache riêng ở `results/stretch/s6/`. Mock tất định nên ba kết quả giống nhau là dự kiến; đây không phải bằng chứng về độ ổn định live hay held-out. Chuỗi tuần minh họa 94%, 91%, 84%, 79%, ngưỡng 85%: cảnh báo tuần 3 và 4. Chuỗi này là ví dụ có sẵn của công cụ, không phải lịch sử vận hành đã đo. Không dùng S6 để thay quyết định REJECT.
