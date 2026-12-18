# Chính sách biên dịch SGK · v1.0

Chủ dự án đã chọn lần lượt 10 phương án dưới đây trong phiên thiết kế. Phạm vi áp dụng là hệ thống biên dịch SGK. Hiệu lực kỹ thuật của từng chức năng được ghi riêng trong ROADMAP.md. Muốn thay đổi chính sách, trình chủ dự án bản so sánh, tác động và phương án phục hồi. Sau khi được duyệt, tạo phiên bản kế tiếp và giữ nguyên bản này.

## D01 · B — Phạm vi
Biên dịch SGK nhiều môn, lớp và bộ sách. Thí điểm Công nghệ 12 Điện – Điện tử, tiếng Việt sang tiếng Anh, DOCX. Giữ thứ tự, đầy đủ nội dung, bảng có thể sửa, công thức, hình gốc, khung đánh dấu, chú thích và bản dịch nhãn bên dưới. Ghi riêng chỗ chưa xác minh.

## D02 · C — Tự chủ toàn sách
Tự lập kế hoạch chi tiết, thực hiện, sửa lỗi cục bộ, lưu phiên bản và chuyển bài khi đủ điều kiện. Chủ dự án quyết định thay đổi mục tiêu, ngoại lệ cuối và nghiệm thu phát hành. Chỉ báo đang chạy khi có tiến trình thực tế.

## D03 · D — Điều phối lai
Một Orchestrator, một bài hoạt động. Trong bài, dịch thuật, hình và bảng có thể chạy song song trên đầu ra tách biệt. Chỉ bộ phận tích hợp ghi bản DOCX làm việc. Người kiểm toán độc lập chỉ đọc sản phẩm, ghi lỗi và bằng chứng. Mỗi lần chạy gắn mã nhiệm vụ, vai trò, đầu vào và đầu ra.

## D04 · D — Hai tầng nghiệm thu
Đối chiếu độc lập với nguồn theo tám tiêu chí Q01–Q08 lần lượt là đủ nội dung, đúng cấu trúc, thuật ngữ nhất quán, hình và nhãn, bảng và đơn vị, công thức và chỉ số, bố cục, toàn vẹn phần đã khoá. Thiếu bằng chứng cho bất kỳ tiêu chí nào thì chưa đạt.

| Điều kiện | Gate 1 từng bài | Gate 2 toàn sách |
|---|---|---|
| Critical, gồm thiếu ý, sai công thức hoặc thông số | 0 | 0 |
| Major, gồm thiếu hình, sai thuật ngữ hoặc chú thích | 0 | 0 |
| Minor, gồm lỗi trình bày nhỏ | Tối đa 3 mỗi bài, có phiếu xử lý | 0 |
| Warning, gồm chữ nguồn mờ | Lưu vị trí và bằng chứng | Đã xử lý hoặc có duyệt ngoại lệ cụ thể |
| Kết quả | Khoá tạm sau kiểm tra | Trình chủ dự án nghiệm thu rồi khoá phát hành |

Không lấy điểm trung bình bù lỗi. Chưa kiểm tra khác với đã kiểm tra và có 0 lỗi.

## D05 · C+D — Phân quyền và phiên bản bất biến
Giữ nguyên bản đã khoá. AI được tạo bản kế tiếp để sửa Minor hoặc Major cục bộ có bằng chứng trên bản khoá tạm. Mọi thay đổi phạm vi, lộ trình, nguồn, thuật ngữ toàn cục hoặc bản phát hành cần chủ dự án duyệt trước. Chặn phát hành khi có Critical. Nếu chưa rõ thẩm quyền, cô lập phần liên quan và trình chủ dự án.
Mỗi thay đổi ghi mã yêu cầu, lý do, bằng chứng, phạm vi, quyền duyệt, bản dự phòng, mã băm trước và sau, kết quả kiểm toán lại và khoá lại. Không xoá nhật ký. Mã băm giúp phát hiện sai lệch. Kho lưu trữ bảo vệ phiên bản cần được kiểm thử riêng.

## D06 · D — Bốn lớp kiểm toán
- L1 chạy kiểm tra bằng chương trình cho mọi nhiệm vụ.
- L2 đối chiếu độc lập chuyên môn từng bài. Người thực hiện không tự nghiệm thu.
- L3 Orchestrator rà phạm vi, thứ tự, điều kiện chuyển từng bài và giai đoạn.
- L4 kiểm toán quản trị độc lập với Orchestrator ở cuối chương, trước phát hành và khi có dấu hiệu vi phạm.

Bằng chứng ghi người hoặc tiến trình, thời điểm, phiên bản chính sách, mã SHA-256 đầu vào và kết quả, tiêu chí, kết luận và đường dẫn chứng cứ. Cấm dùng PASS của bản cũ cho bản mới hoặc hạ chuẩn để đạt. Khi phát hiện PASS sai, ghi sự kiện huỷ hiệu lực, chặn phát hành, xác định ảnh hưởng, sửa và kiểm lại. Giữ lịch sử.

## D07 · D — Phục hồi theo nhiệm vụ con
Dùng Git, máy trạng thái, nhật ký sự kiện và checkpoint. Sao lưu trước chỉnh sửa. Ghi trạng thái sau từng nhiệm vụ con và khi lỗi. Tạo checkpoint sau mỗi bài, bản tổng hợp cuối chương và bản bất biến khi phát hành. Khi khởi động, đọc chính sách, lộ trình, trạng thái, kiểm tra mã băm và checkpoint. Giữ phần hợp lệ, chạy lại phần thiếu hoặc lỗi. Dừng phần có sai lệch trái phép. Chỉ xác nhận lưu bền vững sau khi thử khôi phục ngoài phiên Cloud.

## D08 · D — Ngân sách thích ứng và chống lệch
Mỗi nhiệm vụ có mã, mục tiêu, đầu vào, đầu ra, danh sách tệp được sửa, vùng cấm, ngân sách và tiêu chí dừng. Theo dõi thời gian, công cụ, số Agent, chi phí khi đo được. Không tự tăng hạn mức. Mức cụ thể theo độ phức tạp còn cần cấu hình.
Tối đa ba lần cho một lỗi, tính cả lần đầu. Lần hai đổi phương pháp sau phân tích, lần ba dùng dự phòng. Ngắt sớm khi lặp vô ích, vi phạm khoá, vượt ngân sách, phạm vi hoặc mất toàn vẹn. Ghi lỗi và bằng chứng, tiếp tục phần độc lập hợp lệ trong bài. Đưa phát sinh ngoài phạm vi vào danh sách chờ. Không suy đoán thông số mờ, không bỏ qua Gate 1.

## D09 · D — Giám sát và ngoại lệ
Ghi nhật ký và cập nhật bảng tiến độ sau mỗi nhiệm vụ. Báo cáo tổng hợp cuối chương, cảnh báo ngay khi có sự cố nghiêm trọng, yêu cầu quyết định khi vượt quyền. Báo cáo gồm vị trí trên lộ trình, kết quả, bằng chứng, phần thiếu, sai lệch, rủi ro, quyết định cần xin và bước tiếp. Phân biệt trạng thái chưa kiểm toán, đã kiểm tra và đã nghiệm thu.

## D10 · D — Triển khai theo giai đoạn
Theo P00–P10 trong ROADMAP.md. Mỗi giai đoạn cần đầu ra, kiểm thử đạt, bằng chứng và checkpoint trước khi chuyển. Ưu tiên Codex, Python, Git và GitHub hiện có. Không tự thêm dịch vụ trả phí, API ngoài hay ứng dụng web. Giữ nguyên bản dịch trong giai đoạn thiết lập. Chỉ công bố chức năng đã kiểm chứng.
