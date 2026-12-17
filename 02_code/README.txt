RACK V2.0 – Đề cương và hướng dẫn thực hiện – 01/12/2026
1. Đọc 01_De_cuong_RACK_V2.docx và 02_Huong_dan_thuc_hien_RACK_V2.docx. V2.0 thay thế hai file Word trước; bố cục theo Ro-Ro V1.0, giữ phạm vi RACK.
2. G0: đọc tài liệu, kiểm tra kệ, thiết bị và an toàn, BOM. Không mua trước khi thầy duyệt. bieu_mau chứa các biểu mẫu chưa điền; không phải kết quả.
3. P01: giữ nguyên lịch 126 lượt. Thu tín hiệu theo tài liệu, đọc P01/README.md. Không coi self-test hoặc published_reanalysis.csv là dữ liệu nhóm đo.
4. P02 chỉ sau G1/G2: khóa B*/M*, protocol và lịch. Tạo thư mục P02, sao chép analyze.py, dùng bản sao bieu_mau/run_metadata.csv (đủ tất cả ID, block_id của test). Lưu lịch trước thu thành trials_original.csv và đối chiếu nhãn/split/load/point/energy/repeat trước phân tích. Không thay đổi lịch sau mở kết quả. Dự kiến 18 cal + 216 test; lịch chính thức do nhóm lập và thầy duyệt, không có sẵn trong gói.
   Từ thư mục RACK_V2, ví dụ chạy:
   python P01/analyze.py P02/trials.csv P02/signals P02/results.csv
   python evaluate_p02.py --self-test
   python evaluate_p02.py P02/trials.csv P02/results.csv P02/run_metadata.csv peak100 energy5 P02/summary.csv
   Thay peak100/energy5 bằng B*/M* đã khóa (peak100 hoặc energy100; energy5 hoặc energy20). Công cụ kiểm tra đủ ID theo lịch đưa vào, không xác nhận phê duyệt hoặc QC vật lý.
5. E03: dùng E03_events.csv và E03_sessions.csv để ghi kiểm thử phần cứng. Lưu log gốc, phân biệt thời gian sự kiện, trigger, hiển thị. Firmware chưa có vì chưa chốt thiết bị; chỉ triển khai sau G0/G1.
6. Bàn giao mỗi cổng theo hướng dẫn. Tính mới và hiệu quả chưa được xác nhận. Không có kết quả đo thực tế, firmware hoặc báo giá thực tế trong gói.
