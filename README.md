# bien-dich-tai-lieu
dịch tài liệu tiếng việt sang tiếng anh

## Hồ sơ thiết lập v1.0

Đọc [quy trình](AGENTS.md), [10 quyết định](governance/decisions-v1.md) và [lộ trình](ROADMAP.md). [Kiểm kê P00](audit/P00.json) lưu tên, mã SHA-256, số trang nguồn, tiêu đề bài, bảng, trang có chữ mờ và số ảnh ngay sau từng dấu hình. PDF và DOCX được giữ ngoài Git.

Chạy từ thư mục gốc bằng Python 3.9+ với pdfinfo của Poppler khi kiểm kê sách.

```sh
python3 scripts/check_setup.py
python3 scripts/inventory.py "$PDF" "$DOCX" --check audit/P00.json
```

PDF và DOCX là hai biến đường dẫn tới các tệp có tên như trong P00. Lệnh đầu chạy độc lập với tài liệu. Lệnh sau so sánh đúng bản đã kiểm kê. Giữ nguyên hồ sơ gốc nếu có sai lệch. Để đối chiếu sau khi chính sách thay đổi, chạy tại bản Git P01 trong thư mục riêng.

## Kết quả kiểm tra tại P01

- Hai bản PDF trùng SHA-256. Đối chiếu bằng bản thứ hai và Word Bài 1–4 khớp P00. Thay bằng Word Bài 1–3 bị từ chối.
- 147 trang nguồn, 26 tiêu đề bài, 37 bảng cấp ngoài, 172 vị trí có số và 22 vị trí khác. 20 vị trí đã có hình. Có 11 trang chứa từ “indistinct”. Đây là kiểm đếm cấu trúc, chưa đánh giá chất lượng dịch hoặc nội dung ảnh.
- Đã kiểm tra 10 lựa chọn, 11 giai đoạn và 6 mã băm. Ba thử nghiệm trên bản sao đều phát hiện sai lệch khi đổi D10, thay P04 bằng P05 hoặc sửa AGENTS.md.
- Mã băm cục bộ không chống được người có quyền thay cả dữ liệu và tệp băm. Chưa có khoá kỹ thuật, bản sao ngoài phiên được xác minh hoặc tiến trình tự động. P02 sẽ triển khai trạng thái vận hành riêng.
