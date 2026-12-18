# Lộ trình triển khai · v1.0

Mốc hiện tại là P01, thiết lập chính sách. P02 là việc kế tiếp. Chưa chạy thí điểm hay nghiệm thu sách. Mỗi dòng cần lưu kết quả thử và mã phiên bản Git trước khi chuyển bước.

| Mã | Đầu ra | Kiểm tra bắt buộc |
|---|---|---|
| P00 | Kiểm kê PDF và DOCX trong audit/P00.json | Đối chiếu hai nguồn, phát hiện sai bản Word |
| P01 | AGENTS.md và 10 chính sách v1 | Đúng thứ tự, lựa chọn và mã băm của bộ hồ sơ |
| P02 | Máy trạng thái, lộ trình và nhiệm vụ hiện tại | Từ chối nhảy bước và hai bài hoạt động đồng thời |
| P03 | Khoá, phiên bản, checkpoint và phục hồi | Chặn ghi đè, thử phục hồi sau gián đoạn, kiểm tra bản lưu ngoài phiên |
| P04 | Validator và hai cổng nghiệm thu | Chặn thiếu bằng chứng, sai phiên bản và vượt ngưỡng lỗi |
| P05 | Orchestrator và vai trò độc lập | Chặn tự nghiệm thu, ghi ngoài quyền, thử lại lần thứ tư |
| P06 | Bảng điều khiển, báo cáo và cảnh báo | Đối chiếu nhật ký, thử cảnh báo và trạng thái chưa kiểm tra |
| P07 | Kiểm thử tích hợp | Mô phỏng lệch phạm vi, vòng lặp, lỗi nguồn và phục hồi |
| P08 | Kiểm toán thí điểm Bài 1–4 | Đối chiếu nguồn, lưu kết quả Gate 1 từng bài, kiểm tra cuối chương I |
| P09 | Xử lý Bài 5–26 và 22 vị trí ngoài bài | Kiểm đủ hình, rà chữ mờ, kiểm toán chương và Gate 2 toàn sách |
| P10 | Nghiệm thu hệ thống và bản phát hành | Thử tái sử dụng, kiểm tra khả năng phục hồi và duyệt cuối của chủ dự án |
