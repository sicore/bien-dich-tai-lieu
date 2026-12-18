# Vận hành từ P02
Dùng Python 3.9 trở lên trên Linux. Chạy tại thư mục gốc. ROADMAP.md lưu mốc P01 đã đóng băng. Đọc trạng thái mới bằng các lệnh sau.

    python3 -B scripts/check_setup.py
    python3 -B -m unittest discover -s tests -v
    python3 -B -m scripts.manage status

So sánh checkpoint với Git đã lưu ngoài phiên. Nếu thiếu sự kiện cuối, phục hồi từ nhánh kiểm tra trong một thư mục mới. Chuỗi mã băm chỉ phát hiện thay đổi khi có mốc tin cậy. Kiểm tra lại mã băm PDF và bản DOCX tương ứng trước khi chạy tiếp. Các tệp nhị phân nằm ngoài Git.

Trong P08–09 dùng start N để mở một bài. Với bài đang mở, dùng các lệnh dưới đây. Tệp executor chứa định danh người thực hiện. Báo cáo độc lập dạng JSON theo scripts/gate.py. Chỉ dùng một trong hai lệnh reject hoặc lock cho từng lần kiểm tra.

    python3 -B -m scripts.pilot "$PDF" "$DOCX"
    python3 -B -m scripts.manage submit N --source "$PDF" --product "$DOCX" --proof executor.txt
    python3 -B -m scripts.manage reject N --proof report.json
    python3 -B -m scripts.manage lock N --source "$PDF" --product "$DOCX" --proof report.json

Lệnh pilot chỉ áp dụng P08. Ghi lại kết quả kiểm thử và commit mỗi checkpoint. Không đưa sách vào Git. Giao diện hiện dùng tệp và dòng lệnh. Vai trò do người vận hành cấp, chưa xác thực bằng danh tính bên ngoài. Lịch sử không tự chống được người sửa mã hoặc xoá sự kiện. Cần kiểm toán L4 và duyệt chủ dự án trước phát hành.
