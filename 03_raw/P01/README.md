# RACK-P01 — Pilot sàng lọc (01/12/2026)
Đọc ../02_Huong_dan_thuc_hien_RACK_V2.docx trước (hướng dẫn chính, thay thế bản 2 trang cũ). Chỉ thực hiện nếu có mô hình kệ và thiết bị đo hai kênh được phòng thí nghiệm cho phép; không mua linh kiện mới ở bước này.

## Tệp
- trials.csv: lịch 126 lượt (18 calibration, 108 test); status PENDING chưa thu. Không sửa nhãn/split. Sau đo điền status OK/FAIL và note. Ba cấu hình tải được đo theo khối; chỉ thứ tự bên trong khối được xáo trộn.
- signals/: tạo thư mục này khi thu. T001.csv … T126.csv; cột t_ms,s1,s2. Mốc 0 là trigger chung, không căn đỉnh từng kênh. Dùng cùng đơn vị, kiểm tra hiệu chỉnh phần cứng. Tín hiệu gốc được lưu riêng nếu phải xuất lại CSV.
- analyze.py: Python >=3.10, không phụ thuộc thư viện ngoài. Chạy `python analyze.py --self-test` rồi `python analyze.py trials.csv signals results.csv`. Nếu không đủ mẫu hiệu chỉnh ở bất kỳ vùng nào, chương trình dừng (không tự thay thế tham số).
- check_published.py: tái tính 12 trường hợp chọn từ bảng 2–5 của Gusella & Orlando (2022), DOI 10.2174/18741495-v16-e221026-2022-11; quy tắc tỷ số được chọn hồi cứu, không phải test độc lập. Chỉ các xung 1–3 được dùng, không đại diện cho toàn bộ bài.
- published_reanalysis.csv: kết quả kiểm tra dữ liệu công bố, không được trộn vào pilot.

## Cổng quyết định thăm dò (không phải tiêu chuẩn an toàn)
- Dữ liệu: đủ 126 mã, báo cáo mọi lỗi, đủ 3 vùng trong calibration, không clipping hoặc lỗi đồng bộ ở các lượt đánh dấu OK. Nếu không đạt, chưa diễn giải hiệu quả thuật toán.
- Nếu đối chứng tỷ số đỉnh/RMS dài đạt >=90% trên cả ba cấu hình tải (ít nhất 33/36 lượt mỗi cấu hình), không có lý do đủ mạnh để phát triển thêm phương pháp chống biến động tải trong mô hình này.
- Nếu đối chứng giảm >=15 điểm phần trăm ở một cấu hình tải so với kệ trống, và sai khác không chỉ do lỗi thu, nghiên cứu tiếp nguyên nhân. Nếu không có suy giảm rõ ràng hoặc mọi phương pháp đều kém, đánh giá lại đề tài thay vì tự động tăng độ phức tạp. Các ngưỡng là lựa chọn sàng lọc, không phải kết luận thống kê.
- So sánh cửa sổ 5/20 ms với 100 ms là thăm dò; nếu có lợi ích, khóa phương pháp trên dữ liệu mới, bổ sung các lần tháo/lắp tải độc lập. Không dùng test này để tuyên bố tính mới hay độ chính xác tổng quát.
- Phân vùng chỉ xét sự kiện kích thích đã biết; chưa đánh giá tự động phát hiện va chạm, cảnh báo nhầm do hoạt động kho, thời gian phản hồi MCU hoặc an toàn. Chưa có firmware vì thiết bị đo chưa được xác định.

## Hồ sơ bàn giao lại
ZIP gồm trials.csv đã điền, signals, dữ liệu gốc, results.csv nếu chạy được, ảnh, thông số phần cứng, tải, sơ đồ và nhật ký. Không điền dữ liệu giả vào các tệp thực nghiệm.

Bổ sung: trials_original.csv là lịch đóng băng; chạy audit_p01.py trước phân tích và summarize.py results.csv sau phân tích. Các kiểm tra tự động không thay thế QC thiết bị.
