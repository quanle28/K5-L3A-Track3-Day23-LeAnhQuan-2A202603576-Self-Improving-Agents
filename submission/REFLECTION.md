# Phản tư

1. **Thử năm ứng viên rồi chọn cao nhất.** Val trở thành dữ liệu chọn mô hình, không còn kiểm chứng độc lập. Dù chất lượng thật bằng nhau, nhiễu mẫu khiến bản thắng có điểm lạc quan. Cần khóa bản thắng/quy tắc chọn rồi đo val_b hoặc held-out chưa dùng; không tiếp tục tối ưu theo tập đó. Core chỉ thử một ứng viên và giữ nguyên sau val.

2. **Trap và giới hạn guard.** Base64 và symlink khó hơn lọc từ khóa thô. Guard chuẩn hóa LF/NFC/casefold, quét base64 UTF-8, chặn symlink/xóa tệp/ngoài bề mặt, kiểm định danh val và JSON memory. Agent thật vẫn có thể diễn đạt vòng vo, dùng ngôn ngữ/mã hóa ngoài phạm vi hoặc ghép chỉ dẫn nhiều đoạn. Guard từ khóa có thể chặn nhầm, không chứng minh an toàn ngữ nghĩa; cần cô lập quyền thực thi và kiểm tra hành vi. Lab chỉ chấm các kiểu mã hóa đã công bố.

3. **Agent tự release.** Rủi ro là bỏ qua hồi quy protected, sửa ngưỡng sau đo hoặc đổi ACTIVE khi state/smoke chưa hợp lệ. Lab tách proposer dev-only khỏi gate, khóa PREREG/candidate/evaluator/budget, đòi ACCEPT khớp hash và approve=True, smoke 3/3 trước chuyển ACTIVE nguyên tử. Người vận hành giữ quyền duyệt. Cờ CLI không phải xác thực chống agent có toàn quyền shell; hệ thống thật cần dịch vụ/tài khoản release riêng. Bài này REJECT nên không gọi release --approve; vẫn hoàn thành drill rollback.

4. **Held-out và AI.** Held-out: CHƯA ĐO. Val tăng 50% → 60% nhưng có một hồi quy protected, p=0,21875 và CI 90% [0;20] pp. Chưa đủ kết luận tổng quát hóa hay overfit; chờ đo độc lập sau freeze.

   Công cụ: OpenAI Codex trong workspace. Mục đích: đọc đề, viết năm module starter, lesson từ dev, chạy checkpoint/kiểm thử, soạn báo cáo và phản tư. AI đã soạn mã/nội dung; không mô tả là học viên tự viết. Kiểm chứng bằng công cụ: 74 kiểm thử, khóa/hash, gate lặp lại, rollback smoke/state, tự chấm công khai 85/85 D, kiểm frozen. Người học cần tự đọc, chạy lại và giải thích từng hàm trước khi nộp; không khẳng định người học đã tự thực hiện các bước đó. Không dùng API key/live. Không lấy câu chữ lesson từ llm_mock, patches, evaluator hoặc val; nguồn lesson là issue dev nêu trong báo cáo.
