# Kết luận khoảng trống nghiên cứu – RACK V2 (G0)

10/12/2026 · TV1 – Huỳnh Thanh Vũ

Trong 17 nguồn đã đọc (9 tài liệu được giao, 8 nguồn nhóm tự tìm), chưa thấy nghiên cứu nào hiệu chỉnh bộ phân vùng va chạm khi kết cấu chưa có tải, rồi kiểm tra lại mà không hiệu chỉnh thêm khi tải đặt trên kết cấu thay đổi. Giá trị của đề tài nằm ở phép kiểm chứng có đối chứng này trên mô hình kệ, với hai cảm biến và xử lý trên vi điều khiển; không nằm ở một thuật toán mới.

## Những gì đã có

Các ý sau đã có trong tài liệu, nên đề tài không nhận là mới:

- **Phát hiện va chạm kệ bằng gia tốc kế:** thực nghiệm [1]; bằng sáng chế [6].
- **Báo vị trí va chạm trên kệ:** theo cảm biến nào kích hoạt [16, claim 13]; suy từ dữ liệu xe nâng [7, claim 12].
- **Chọn vùng bằng so đỉnh hai cảm biến:** [12], gắn trên xe nâng, 4 vùng.
- **Phân loại vùng va chạm có kiểm tra độc lập liên phòng thí nghiệm:** [14].
- **Định vị va chạm chạy trên MCU, có báo RAM/Flash/độ trễ:** [11].
- **Dùng tỷ số giữa các kênh để loại biên độ hoặc lực kích thích:** [2], [4], [9], [10].

Peak, RMS, log-ratio, nearest centroid và việc dùng ít cảm biến đều không phải mới, như mục 2.2 của đề cương đã nêu.

## Nguồn gần nhất và điểm khác

| Nguồn | Đã làm | Khác với RACK V2 |
| --- | --- | --- |
| [9] Li et al. 2025 | Định vị tải (kể cả va đập) trên dầm có khối lượng thay đổi | Cần biết trước khối lượng và dạng mode; dầm 1D; giải trên PC |
| [4] FMBM, JSV 2022 | Định vị hư hỏng bằng 2 cảm biến khi điều kiện biên thay đổi | Huấn luyện trên nhiều mức điều kiện; định vị hư hỏng, không phải va chạm |
| [10], [2] | Hiệu chỉnh một tham chiếu rồi thử điều kiện mới | Đổi đầu va, nhiệt độ, góc; không đổi tải trên kết cấu; tấm composite, 6 PZT |
| [5] Rohrer et al. 2024 | Thêm khối lượng 2,6–19,9 kg lên kết cấu | Chỉ có rung môi trường; định vị hư hỏng |
| [1] Gusella & Orlando 2022 | Tỷ số hai kênh tách được 12/12 va búa (nhóm tái tính) | Tải cố định; ngưỡng chọn hồi cứu; tác giả định vị bằng strain gauge |

## Khoảng trống và hệ quả cho đề cương

Trong các nguồn đã đọc, chưa thấy phép kiểm tra có đối chứng cho ba câu hỏi sau:

- Bộ phân vùng hai kênh hiệu chỉnh một lần khi kệ trống suy giảm bao nhiêu khi tải trên kệ thay đổi (RQ1)?
- Cửa sổ tín hiệu sớm có giảm được mức suy giảm đó không (RQ2)?
- Cách làm này có chạy được trên vi điều khiển không (RQ3)?

Hệ quả cho hai giả thuyết:

- **H1 có căn cứ gián tiếp.** Khối lượng thêm lên kết cấu làm đổi đáp ứng rung [4], [5], [9]; rung do thao tác đặt hàng phụ thuộc mức tải [6]. Chưa nguồn nào đo trực tiếp độ lệch của log-ratio do tải.
- **H2 là câu hỏi mở.** Nguồn duy nhất so độ dài cửa sổ [13] thấy cửa sổ dài chính xác hơn khi tải không đổi. Kết quả âm tính cho H2 vẫn có giá trị nếu đối chứng công bằng.

Đóng góp dự kiến: dữ liệu có nhãn và so sánh ghép cặp B\*/M\* trên các khối tải độc lập (P02), kèm số liệu tài nguyên MCU báo theo cách của [11].

## Giới hạn của kết luận

- Chỉ gồm 17 nguồn, tìm theo từ khóa của hướng dẫn G0; đây không phải tổng quan hệ thống.
- Trạng thái bằng sáng chế lấy theo Google Patents, không phải kết luận pháp lý.
- Kết quả trên mô hình kệ V lỗ với con lắc không chuyển sang kệ thật hay va xe nâng. [1] cho thấy va xe nâng có gia tốc đỉnh nhỏ hơn va búa khoảng 16–24 lần.

Số trong ngoặc vuông là `id` trong `literature.csv`; [1]–[9] trùng đánh số mục 7 của đề cương. Ghi chú chi tiết từng nguồn nằm trong `RACK_V2_tong_quan_tai_lieu_ra_soat.md`.
