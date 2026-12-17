# RACK V2 – Giải thích 17 tài liệu tham khảo (bản để rà soát chéo)

- **Đề tài:** Nghiên cứu hệ thống nhúng phân vùng va chạm trên kệ hàng logistics trong điều kiện tải trọng thay đổi (RACK V2.0)
- **Người lập:** TV1 – Huỳnh Thanh Vũ
- **Người rà soát:** TV2 – Phan Hữu Ý (Bảng phân công, hạng mục 1: đọc kiểm tra chéo ma trận tài liệu)
- **Ngày lập:** 10/12/2026
- **Tệp đi kèm:** `literature.csv` (17 dòng, id 1–17)

---

## 0. Hướng dẫn rà soát

1. Với mỗi nguồn ở mục 3: mở link gốc, đối chiếu phần "Nội dung chính" và "Số liệu", rồi đánh dấu các ô trong "Việc cần rà soát".
2. Ghi sai lệch ngay dưới nguồn đó theo dạng `> TV2: ...`, kèm trang/bảng/claim làm bằng chứng.
3. Kiểm tra các lỗi đã biết ở mục 4 và các đề xuất chỉnh đề cương ở mục 5.
4. Ký mục 6 khi xong.

**Lưu ý quan trọng:** phần lớn ghi chú này được lập với công cụ AI hỗ trợ đọc. Hướng dẫn G0 (mục 2) yêu cầu không chỉ dùng kết quả do AI tóm tắt. Vì vậy người rà soát phải mở nguồn gốc, không chỉ đọc file này. Nguồn nào không mở được toàn văn thì cột `decision` phải ghi "chưa xác minh".

**Ký hiệu mức đọc:**

| Ký hiệu | Nghĩa |
| --- | --- |
| TV | Đã đọc toàn văn (HTML hoặc PDF) |
| AC | Chỉ đọc ảnh chụp trang: tóm tắt, mở đầu, các đoạn trích |
| TT | Chỉ đọc tóm tắt |
| BSC | Đọc trang bằng sáng chế (mô tả + yêu cầu bảo hộ) |

---

## 1. Kết luận chính

**Khoảng trống (bản nháp cho "1 trang khoảng trống" của G0).** Trong 17 nguồn đã đọc, chưa thấy nghiên cứu nào làm cùng lúc ba việc sau:
- hiệu chỉnh bộ phân vùng va chạm chỉ bằng dữ liệu đo khi kết cấu chưa có tải;
- kiểm tra lại bộ phân vùng đó khi tải đặt trên kết cấu thay đổi;
- dùng hai cảm biến và chạy trên vi điều khiển.

Ba nguồn gần nhất đều thiếu ít nhất một trong các điểm trên:
- **#9** định vị tải trên dầm có khối lượng thay đổi, nhưng phải biết trước khối lượng và dạng mode (cần mô hình vật lý).
- **#4** chịu được điều kiện biên thay đổi, nhưng phải huấn luyện ở nhiều mức điều kiện.
- **#10, #2** đổi điều kiện của *va đập* (đầu va, nhiệt độ), không đổi tải trên kết cấu.

Câu khoảng trống nên viết là "chưa thấy trong các nguồn đã đọc", không viết "chưa từng có".

**Những gì đã có, không được nhận là mới:**
- Phát hiện va chạm kệ bằng rung: #1, #6.
- Báo vị trí va chạm trên kệ: #16 (claim 13), #7 (claim 12, dùng dữ liệu xe nâng).
- So đỉnh 2 cảm biến để chọn vùng: #12 (trên xe nâng).

**H2 chưa có nguồn ủng hộ.** Nguồn duy nhất so độ dài cửa sổ (#13) thấy cửa sổ dài chính xác hơn, dù tải không đổi. H2 nên được trình bày là câu hỏi mở.

### Trả lời bốn câu hỏi tìm kiếm của G0

| Câu hỏi (Hướng dẫn mục 2) | Nguồn | Kết luận |
| --- | --- | --- |
| Pallet rack impact monitoring: đã phân vùng hay chỉ phát hiện? Kệ đầy hay trống? | #1, #6, #7, #8, #12, #16 | Phát hiện là phổ biến. Vị trí thì có ở các dạng: cảm biến nào kích hoạt (#16), suy từ dữ liệu xe nâng (#7), 4 vùng trên thân xe nâng (#12). #1 thử trên kệ có tải cố định và định vị bằng strain gauge. Chưa thấy phân vùng chỉ từ 2 kênh gắn trên kệ. |
| Impact localization varying mass load: có kiểm tra tải mới mà không hiệu chỉnh lại? | #2, #4, #5, #9, #10, #14 | #10, #2: hiệu chỉnh một tham chiếu rồi thử điều kiện mới, nhưng đổi khối lượng đầu va. #9: đổi khối lượng kết cấu nhưng cần biết trước tham số. #4: đổi điều kiện biên, huấn luyện nhiều mức. #5: đổi khối lượng kết cấu, chỉ có rung môi trường. |
| Early response / time window / RMS ratio: dùng tín hiệu nào, có đối chứng dài và ngắn? | #10, #11, #12, #13 | Chỉ #13 so độ dài cửa sổ (5/10/20 ms, tải không đổi): cửa sổ dài luôn tốt hơn. Chưa thấy so log-ratio RMS ngắn và dài khi tải thay đổi. |
| Embedded vibration impact detection: cảm biến, tốc độ, RAM, độ trễ, có chạy MCU thật? | #11, #12 | #11: 4 PZT, 100 kHz, nRF52840, RAM khoảng 162 KB, 333 ms. #12: IMU 100 Hz, nRF52832, IMU mất 20 ms để thức. Cả hai không làm trên kệ. |

---

## 2. Bảng tra nhanh

| id | Đề cương | Nguồn | Mức đọc | Vai trò với RACK V2 |
| --- | --- | --- | --- | --- |
| 1 | [1] | Gusella & Orlando 2022 | TV | Căn cứ baseline tỷ số hai kênh; giới hạn va búa ≠ va xe nâng |
| 2 | [2] | Xiao et al. 2025 | TV (preprint) | Hiệu chỉnh một tham chiếu, thử điều kiện mới; chuẩn hóa theo mẫu |
| 3 | [3] | Fu et al. 2025 | TT | Động cơ ít cảm biến, tốc độ thấp |
| 4 | [4] | FMBM, JSV 2022 (ĐH Patras) | AC | Hướng ngược: huấn luyện nhiều điều kiện; hàm truyền 2 cảm biến |
| 5 | [5] | Rohrer et al. 2024 | TT + trang dữ liệu | Khối lượng trên kết cấu thay đổi (căn cứ H1); dữ liệu công khai |
| 6 | [6] | EP3465228B1 | BSC | Phát hiện va chạm kệ đã được bảo hộ |
| 7 | [7] | EP4653377A1 | BSC | Phân loại và vị trí va chạm kệ (dùng dữ liệu xe nâng) |
| 8 | [8] | WO2025104453A1 | BSC | Giám sát biến dạng tĩnh, ít trùng |
| 9 | [9] | Li et al. 2025 | AC | Nguồn trùng gần nhất; dùng để viết hẹp khoảng trống |
| 10 | – | Seno & Aliabadi 2019 | TV | Khuôn mẫu "hiệu chỉnh một lần"; lân cận gần nhất bền hơn ANN |
| 11 | – | Katsidimas et al. 2023 | TV | Khung báo cáo RQ3 (Flash/RAM/độ trễ) |
| 12 | – | Ramaut et al. 2025 | TV (preprint) | Phương pháp gần nhất: so đỉnh 2 nút |
| 13 | – | Humer et al. 2025 | TV (preprint) | Duy nhất so độ dài cửa sổ; bằng chứng ngược chiều H2 |
| 14 | – | Chiominto et al. 2026 | TV | Phân loại theo vùng; mẫu kiểm tra độc lập cho P02 |
| 15 | – | Bernuzzi et al. 2021 | TV | Đặc tính động của kệ thép |
| 16 | – | US9633539B2 / US9383275B2 | BSC | Báo vị trí va chạm trên kệ đã có claim |
| 17 | – | Kundu 2014 | TT | Lý thuyết; giải thích việc không dùng TDOA |

Các id 10–17 là nguồn nhóm tự tìm thêm, chưa có trong mục 7 của đề cương.

---

## 3. Giải thích từng nguồn

### #1 – Gusella & Orlando (2022): thí nghiệm va chạm xe nâng trên kệ CFS — đề cương [1]

- **Thông tin:** Gusella F., Orlando M. *Experimental Investigation of the Forklift Truck Impact on CFS Pallet Racks.* The Open Civil Engineering Journal 16, e187414952210250. https://doi.org/10.2174/18741495-v16-e221026-2022-11
- **Mức đọc:** TV (HTML).

**Nội dung chính**
- Kệ pallet thật, 3 khoang × 3 tầng; khoang dài 2700 mm, tầng cách nhau 2000 mm. Cột thép thành mỏng S350, có giằng chéo theo hướng ngang lối đi.
- Tải: pallet 800 kg; 0 kN ở tầng 1, 16 kN ở tầng 2, 48 kN ở tầng 3. Tải giữ cố định suốt thí nghiệm.
- Kích thích:
    - Búa va HT1, HT2 theo EN 15512 / AS 4084, tại độ cao 0,4 m (base) và tại tầng 1.
    - Một lần xe nâng va thật (FI) khi thao tác pallet ở tầng 1.
    - Mọi kích thích chỉ theo hướng ngang lối đi; mỗi lần thử có 5 xung.
- Đo: gia tốc kế phương ngang (bảng ghi kênh a1, a2) và strain gauge trên giằng chéo dưới (e1, e2, e4). Bài không nêu model cảm biến hay tần số lấy mẫu.
- Kết luận của tác giả:
    - Một gia tốc kế mỗi hai khoang là đủ để phát hiện va chạm.
    - Strain gauge mới là công cụ để định vị và ước ứng suất.
    - Va búa theo tiêu chuẩn không tái hiện được phản ứng khi xe nâng va thật.

**Số liệu cần đối chiếu**

| Thử nghiệm | Lực đỉnh (N) | a1 max (m/s²) | a2 max (m/s²) | Biến dạng max (µm/m) |
| --- | --- | --- | --- | --- |
| HT1 base | 369–597 | 7 | 15,6 | 19 (e4) |
| HT2 base | 732–946 | 15,3 | 20,9 | 20,5 (e4) |
| HT1 tầng 1 | 915–1171 | 38,7 | 34,5 | 29,4 (e4) |
| HT2 tầng 1 | 1002–1127 | 38 | 36,1 | 29,2 (e1) |
| FI (xe nâng) | không ghi | 2,4 | 1,5 | 305,6 (e4) |

Gói P01 (`check_published.py`) chỉ dùng xung 1–3. Xung 1 được gán vùng A, xung 2 vùng M, xung 3 vùng B. Kết quả nằm trong `published_reanalysis.csv`:

| Thử nghiệm | Xung 1 (A): a / b | Xung 2 (M): a / b | Xung 3 (B): a / b |
| --- | --- | --- | --- |
| HT1 base | 7 / 1,6 | 2,5 / 3,5 | 2,1 / 10,2 |
| HT2 base | 15,3 / 4 | 3,4 / 3,9 | 3 / 20,9 |
| HT1 tầng 1 | 38,7 / 4,5 | 10,8 / 13,7 | 3,5 / 32,2 |
| HT2 tầng 1 | 38 / 3,3 | 12,4 / 13,1 | 4,1 / 32,1 |

**Liên hệ RACK V2**
- **Căn cứ chọn baseline tỷ số hai kênh (B1/B2).** Kết quả tái tính 12/12 chỉ cho thấy tỷ số tách được va búa trên kệ có tải cố định. Ngưỡng 2 và 0,5 được chọn hồi cứu, không có tập kiểm tra độc lập.
- **Gia tốc khi xe nâng va thật rất nhỏ.** Giá trị đo được nhỏ hơn va búa ở tầng 1 khoảng 16–24 lần. Áp ngưỡng lên FI cho a1/a2 = 1,6, tức vùng M. Muốn biết đúng hay sai cần biết xe va vào cột nào.
- **Tác giả không định vị bằng gia tốc kế.** Họ dùng strain gauge, còn đề tài dùng gia tốc kế cho cả phát hiện lẫn phân vùng. Vì vậy đề tài phải tự chứng minh phần phân vùng.
- **Tải cố định** nên bài này không kiểm được H1. Dùng bài này để giải thích vì sao đề tài không thử bằng xe nâng.

**Việc cần rà soát**
- [ ] Mở Bảng 2–5, đối chiếu 12 cặp giá trị a/b ở bảng trên.
- [ ] Đối chiếu hình bố trí: xung 1/2/3 có đúng là va vào cột có cảm biến A / cột kề / cột có cảm biến B không.
- [ ] Kiểm số liệu FI và đoạn kết luận về vai trò của strain gauge.
- [ ] Ghi lại nếu bài có nêu model cảm biến hoặc tần số lấy mẫu.

### #2 – Xiao, Sharif-Khodaei & Aliabadi (2025): GPR + trung bình mô hình Bayes — đề cương [2]

- **Thông tin:** *Robust impact localisation on composite aerostructures using kernel design and Bayesian-inspired model averaging under environmental and operational uncertainties.* Structural Health Monitoring. https://doi.org/10.1177/14759217251362397. Preprint: https://arxiv.org/abs/2501.18393 (tiêu đề preprint ghi "Bayesian fusion").
- **Mức đọc:** TV bản preprint arXiv; bản tạp chí chưa mở.

**Nội dung chính**
- Tấm composite M21/T800, 290 × 200 × 4 mm, cùng nhóm Imperial College với #10.
- 6 PZT; thử bằng tháp thả và búa tay chỉ dùng 4 PZT ở góc. Lấy mẫu 200 kHz hoặc 2 MHz; đầu vào là TDOA.
- Hiệu chỉnh bằng quả thả 100 g tại 35 điểm lưới 20 mm, ở 24 °C. Sau đó thử các điều kiện mới:
    - độ cao thả cao hơn (HEI);
    - va xiên 45° (ANG);
    - 70 °C (TEM);
    - tháp thả 5,5 kg / 6 J (DT), tức khối lượng lệch 55 lần so với tham chiếu.
- Phương pháp:
    - GPR với kernel RBF, cosine, kernel tích (COMP) và kernel đa nhiệm.
    - Gộp các kernel bằng trung bình mô hình Bayes (BMA).
    - Chuẩn hóa TDOA theo mẫu: chia mỗi vector cho độ dài của nó.

**Số liệu cần đối chiếu**
- COMP, 6 cảm biến, sai số trung bình / lớn nhất: TEM 6,1 / 12,4 mm; ANG 6,5 / 15,7 mm; HEI 6,1 / 15,0 mm; DT 16,1 mm (trung bình).
- BMA khi bớt cảm biến: 8,2 mm với 5 cảm biến, 16,2 mm với 4 cảm biến.
- Bài tự mâu thuẫn: kết luận ghi 12,9 mm cho 4 cảm biến, còn mục 7.1 ghi 16,2 mm.

**Liên hệ RACK V2**
- **Cùng khung "hiệu chỉnh một tham chiếu rồi thử điều kiện mới"** như thiết kế cal khi kệ trống → test khi có tải. Nhưng bài đổi điều kiện va đập, không đổi tải trên kết cấu.
- **Chuẩn hóa theo mẫu cùng ý với log-ratio:** bỏ độ lớn, giữ tỷ lệ giữa các kênh, để đặc trưng không phụ thuộc năng lượng va.
- **Sai số tăng gấp đôi khi bớt từ 5 xuống 4 cảm biến.** Với chỉ 2 kênh, đề tài nên phân vùng chứ không tính tọa độ.
- **Bài không xét cửa sổ sớm.** Đề cương đang gắn [2] với "cửa sổ tín hiệu sớm" là chưa đúng (xem mục 5).

**Việc cần rà soát**
- [ ] Mở bản tạp chí (SAGE), xác nhận tiêu đề và số liệu có giống preprint không.
- [ ] Kiểm chỗ mâu thuẫn 12,9 và 16,2 mm.
- [ ] Xác nhận số cảm biến và tần số lấy mẫu.

### #3 – Fu et al. (2025): CNN cho từng nút + hợp nhất Bayes, ít cảm biến — đề cương [3]

- **Thông tin:** Fu Y., Wang Z., Maghareh A., Dyke S., Jahanshahi M., Shahriar A., Zhang F. *Effective structural impact detection and localization using convolutional neural network and Bayesian information fusion with limited sensors.* Mechanical Systems and Signal Processing (online 12/11/2024). https://doi.org/10.1016/j.ymssp.2024.112074
- **Mức đọc:** TT (bản ghi thư viện NTU). Trang Elsevier và kho DR-NTU không mở được.

**Nội dung chính**
- Động cơ: phần lớn phương pháp hiện có dành cho tấm composite máy bay, dùng nhiều cảm biến đồng bộ tốc độ cao. Hạ tầng và nơi ở ngoài Trái Đất lại cần đo trên diện rộng với tốc độ thấp. Phương pháp phải chịu được mất cảm biến và sai số đo.
- Phương pháp: mỗi nút cảm biến có một CNN riêng; kết quả các nút được hợp nhất bằng lý thuyết Bayes; có xét sai số đo và sai số mô hình.
- Kiểm chứng: minh họa trên kết cấu 1D, kiểm chứng bằng mô phỏng số trên mái vòm geodesic 3D. Tóm tắt không có số liệu và không nhắc thí nghiệm thật.

**Liên hệ RACK V2:** dùng cho phần đặt vấn đề, vì động cơ ít cảm biến, tốc độ thấp, kết cấu xây dựng gần với đề tài. Không trích kết quả cho đến khi đọc toàn văn.

**Việc cần rà soát**
- [ ] Tìm toàn văn (DR-NTU: https://hdl.handle.net/10356/182789 hoặc thư viện trường).
- [ ] Ghi số cảm biến cụ thể và xác nhận bài có thí nghiệm thật hay không.
- [ ] Cột `decision` phải ghi "chưa xác minh" cho đến khi đọc được toàn văn.

### #4 – Functional Model Based Method (ĐH Patras, JSV 2022) — đề cương [4]

- **Thông tin:** *Damage precise localization under varying operating conditions via the vibration-data-based Functional Model method: Formulation and experimental validation.* Journal of Sound and Vibration (2022). https://www.sciencedirect.com/science/article/pii/S0022460X22002899. Ảnh chụp không có tên tác giả; lời cảm ơn ghi tài trợ của ĐH Patras.
- **Mức đọc:** AC (tóm tắt, mở đầu, đoạn trích từng mục). Chưa có toàn văn.

**Nội dung chính**
- Bài toán: tìm tọa độ chính xác của hư hỏng khi điều kiện vận hành thay đổi. Tác giả kể các điều kiện vận hành gồm nhiệt độ, gió, tải và điều kiện biên.
- Hai hướng trước đó:
    - Dựa trên mô hình phần tử hữu hạn: cần nhiều cảm biến, cập nhật mô hình tốn kém.
    - Dựa trên dữ liệu kiểu chia vùng: mỗi vùng ít nhất một cảm biến, chỉ cho vị trí gần đúng.
- Phương pháp FMBM:
    - Mô hình chuỗi thời gian VFP-ARX có tham số phụ thuộc một "vector lập lịch" gồm tọa độ hư hỏng và điều kiện vận hành.
    - Pha huấn luyện (offline) dùng tín hiệu từ một mẫu điều kiện đã biết và một mẫu vị trí hư hỏng.
    - Pha kiểm tra ước lượng cả vị trí lẫn điều kiện từ tín hiệu mới, không cần đo điều kiện.
- Hai phiên bản:
    - Có đo lực kích thích.
    - Chỉ đo đáp ứng: dùng hàm truyền giữa hai cảm biến, bằng phổ chéo chia cho phổ tự của cảm biến được coi là đầu vào giả.
- Thí nghiệm:
    - Tấm nhôm 1000 × 800 × 2 mm, khoảng 4,3 kg, treo bằng kẹp hai tấm thép siết bằng bu lông.
    - Điều kiện thay đổi là lực siết kẹp, giá trị nguyên từ 5 đến 13 Nm.
    - Hư hỏng được mô phỏng bằng một khối lượng nhỏ gắn tại một điểm.
    - Chỉ 2 cảm biến rung; hàng trăm thí nghiệm.
- Kết quả: tác giả báo độ chính xác cao, bản có đo lực nhỉnh hơn. Ảnh chụp không có số liệu sai số.

**Liên hệ RACK V2**
- **Hướng ngược với "hiệu chỉnh một lần".** #4 chịu được điều kiện thay đổi nhờ huấn luyện trên nhiều mức điều kiện. Nếu P01 cho thấy suy giảm lớn, đây là hướng xử lý đã có trong tài liệu, nhưng tốn công thu dữ liệu hơn.
- **Hàm truyền hai cảm biến là dạng theo tần số của tỷ số hai kênh.** Có thể dùng để giải thích vì sao log-ratio không cần đo lực con lắc.
- **Khối lượng nhỏ gắn thêm đã đủ làm đổi đáp ứng.** Đây là thêm một căn cứ cho H1.
- **Ba vùng, hai cảm biến.** Bài phê bình kiểu chia vùng "mỗi vùng một cảm biến", còn đề tài có vùng M không có cảm biến riêng. Nên nói rõ điểm này khi mô tả phương pháp.

**Việc cần rà soát**
- [ ] Mở toàn văn qua thư viện: ghi tác giả, số tập/trang, DOI.
- [ ] Ghi sai số định vị bằng số và vị trí đặt 2 cảm biến.
- [ ] Kiểm Table 1 xem thực tế dùng những mức lực siết nào.
- [ ] Cột `fulltext_status` và `decision` phải phản ánh đúng là mới đọc ảnh chụp (xem mục 4.2).

### #5 – Rohrer, Moeller, Lenzen & Casciati (2024): bãi thử ảnh hưởng môi trường và vận hành — đề cương [5]

- **Thông tin:** *A Testing Field for Studies of Environmental and Operational Effects in Structural Damage Localization of Mechanical Structures.* Structural Control and Health Monitoring (2024). https://doi.org/10.1155/2024/3970794. Bộ dữ liệu: https://opara.zih.tu-dresden.de/handle/123456789/718 (DOI dữ liệu 10.25532/OPARA-524).
- **Mức đọc:** TT (bản ghi thư mục) + trang bộ dữ liệu. Bài báo chưa mở.

**Nội dung chính**
- Hai kết cấu cơ khí giống hệt nhau: một trong phòng thí nghiệm (điều kiện cố định), một ngoài trời (thời tiết thật). Cả hai được thay đổi khối lượng và độ cứng.
- 24 gia tốc kế PCB393A03 mỗi kết cấu. Kích thích là rung môi trường, không có va đập. Ghi 10 kHz, hạ xuống 1 kHz, mỗi lần đo 10 phút.
- Khối lượng thêm trong phòng thí nghiệm: 2,6 / 4,2 / 5,7 / 7,1 / 8,8 / 11,3 / 19,9 kg, tại vị trí 1–2 và 5–6, cùng một bộ tham chiếu không thêm khối lượng.
- Dữ liệu khoảng 449 GB, giấy phép CC BY-NC-SA 4.0, chia thành các file ZIP khoảng 1,5 GB.

**Liên hệ RACK V2**
- Cùng với #9, đây là nguồn thay đổi có hệ thống khối lượng đặt trên kết cấu, nên là căn cứ cho H1. #5 có thêm lợi thế là dữ liệu công khai.
- Dữ liệu chỉ có rung môi trường. Có thể dùng để xem khối lượng làm lệch tỷ số biên độ giữa hai cảm biến bao nhiêu, nhưng không kiểm được độ chính xác phân vùng va chạm.

**Việc cần rà soát**
- [ ] Mở bài báo: đọc phần kết quả và các phương pháp định vị đã thử.
- [ ] Tải `Datasheet.pdf` của bộ dữ liệu: hình học kết cấu, vị trí cảm biến; kiểm có mức 1,1 kg không (bản CSV cũ có ghi).
- [ ] Mở thử link dữ liệu đã sửa ở cột `doi_url` (xem mục 4.1).

### #6 – EP3465228B1: Racking protection device (Three Smith Group) — đề cương [6]

- **Thông tin:** https://patents.google.com/patent/EP3465228B1/en. Ưu tiên 23/05/2016, cấp 09/03/2022. Google Patents ghi "Active"; đây không phải kết luận pháp lý.
- **Mức đọc:** BSC.

**Nội dung chính**
- Thiết bị gắn chân kệ bằng nam châm, gồm một gia tốc kế 1 trục, cảm biến nghiêng chống tháo, đèn LED cảnh báo.
- Va nhẹ được nhận khi tần số đỉnh nằm giữa mức min và max trong một khoảng thời gian; thiết bị đếm số va nhẹ và cảnh báo khi vượt số lần. Va nặng được nhận khi vượt mức max. Không có giá trị ngưỡng cụ thể.
- Để chống báo nhầm, thiết bị bỏ qua khoảng đầu sau khi vượt ngưỡng min. Lập luận đi kèm:
    - Đặt hàng gây rung chủ yếu theo phương đứng, còn xe va gây rung ngang.
    - Rung do đặt hàng phụ thuộc mức tải và chiều cao tầng.
- Mỗi thiết bị chỉ là một điểm đo. Ý phối hợp với bộ phát trên xe để ghi vị trí chỉ nằm trong phần mô tả, không có trong claim.

**Liên hệ RACK V2:** cảnh báo va chạm kệ bằng rung đã được bảo hộ, nên đề tài không thể nhận phần này là mới. Lập luận về rung do đặt hàng ủng hộ H1. Ý tưởng lọc rung do đặt hàng cũng đã có. Gợi ý cho E03: chọn trục đo ngang để giảm ảnh hưởng của rung khi đặt hàng.

**Việc cần rà soát**
- [ ] Đọc claim 1 và claim 10–11 trên Google Patents.
- [ ] Kiểm trạng thái pháp lý trên EPO Register, không chỉ dựa vào Google Patents.

### #7 – EP4653377A1: Collision classification on a shelf system (Jungheinrich) — đề cương [7]

- **Thông tin:** https://patents.google.com/patent/EP4653377A1/en. Ưu tiên 23/05/2024, công bố 26/11/2025; đơn đang chờ xét.
- **Mức đọc:** BSC (claim + mô tả).

**Nội dung chính**
- **Claim 1:**
    - Cảm biến trên kệ đo cường độ va (đỉnh gia tốc, xung lượng hoặc năng lượng) rồi so với ngưỡng; vượt ngưỡng thì gửi tín hiệu.
    - Xe nâng nhận tín hiệu và phân loại sự kiện bằng dữ liệu trạng thái của xe.
    - Các loại sự kiện gồm cả loại xe không gây ra và loại xe gây ra.
- **Claim phụ:**
    - Claim 9: xác định mức rung.
    - Claim 10: dùng cường độ tín hiệu nhận được.
    - Claim 12: xác định vị trí va chạm từ dữ liệu trạng thái và loại va chạm.
    - Claim 15: hệ thống tương ứng.
- Phần mô tả suy vị trí va chạm từ hành trình cột nâng.
- Không claim nào đề cập tải trên kệ.

**Liên hệ RACK V2:** phân loại và định vị va chạm kệ đã có trong claim, nhưng dựa vào dữ liệu xe nâng. Điểm khác của đề tài là chỉ dùng tín hiệu đo trên kệ.

**Việc cần rà soát**
- [ ] Đọc claim 1, 9, 10, 12, 15.
- [ ] Kiểm tình trạng đơn (đã cấp hay chưa).

### #8 – WO2025104453A1: Warehouse rack monitoring system (Rack Collapse Prevention) — đề cương [8]

- **Thông tin:** https://patents.google.com/patent/WO2025104453A1/en. Người sáng chế Craig Attwell. Ưu tiên GB 16/11/2023, công bố 22/05/2025. Google ghi "Ceased".
- **Mức đọc:** BSC.

**Nội dung chính**
- Hệ thống không đo va chạm. Nó đo độ lệch ngang của chân kệ bằng cảm biến khoảng cách laser, chiếu dọc dãy kệ tới gương phản xạ ở đầu kia, đặt theo cặp trái/phải.
- Đọc mỗi 1–2 phút, dung sai ±10%. Chỉ cảnh báo khi độ lệch kéo dài hơn khoảng 30 s, để bỏ qua dịch chuyển tạm thời khi bốc dỡ.
- Chân bị lệch được xác định bằng công thức Int(d/d₁)+1.

**Liên hệ RACK V2:** đây là giám sát biến dạng tĩnh, ít trùng với đề tài. Đề cương xếp [8] vào nhóm "biến dạng" là đúng.

**Việc cần rà soát**
- [ ] Đọc claim 1 và đoạn mô tả về chu kỳ đọc, dung sai, thời gian 30 s.
- [ ] Kiểm trạng thái "Ceased".

### #9 – Li, Zhang, Jiang & Ding (2025): định vị tải động trên dầm có tham số thay đổi — đề cương [9]

- **Thông tin:** *A rapid method for localization and identification of dynamic loads in time-varying continuous structures.* Measurement 247 (15/04/2025), bài 116788. https://doi.org/10.1016/j.measurement.2025.116788. Trang còn nút "Show more", nên có thể còn tác giả khác.
- **Mức đọc:** AC (highlights, tóm tắt, mở đầu, trích đoạn). Chưa có toàn văn.

**Nội dung chính**
- Bài toán: kết cấu có khối lượng, độ cứng hoặc độ cản thay đổi theo thời gian (tên lửa đang bay, cầu có tàu chạy, đường ống). Cần tìm cả vị trí và lịch sử thời gian của tải động.
- Mô hình: dầm Euler–Bernoulli với ρ(t), c(t), E(t) thay đổi chậm, coi là không đổi trong mỗi bước thời gian ngắn. Dao động được tách sang không gian mode và giải ngược bằng phương pháp IWKB.
- Ý chính để định vị:
    - Với một tải tập trung f(t) tại x_f, lực mode thứ r là p_r(t) = f(t)·W_r(x_f), r = 1, 2.
    - Lấy tỷ số p₁/p₂ thì f(t) bị khử, chỉ còn phụ thuộc vị trí.
    - Bài tìm điểm cắt không của một hàm hiệu thay vì duyệt mọi vị trí (gọi là NTM).
- Kiểm chứng: 3 trường hợp mô phỏng có và không có nhiễu. Thí nghiệm trên ống vuông PMMA dài 0,5 m, tiết diện 25 × 25 mm, thành 2 mm, ngàm ở đáy; nước chảy ra qua lỗ 20 mm nên khối lượng giảm dần.
- Kết quả theo highlights: chính xác hơn IW-ELM; khâu định vị nhanh hơn trên 80% khi chọn bước thời gian phù hợp. Các tham số thay đổi theo thời gian được coi là đã biết.

**Liên hệ RACK V2**
- **Nguồn trùng gần nhất với H1.** Bài có định vị tải (kể cả va đập) trên kết cấu đổi khối lượng. Khoảng trống phải viết hẹp lại: #9 cần biết trước khối lượng và dạng mode, còn đề tài hiệu chỉnh bằng dữ liệu đo khi kệ trống và không biết tải.
- **Tỷ số khử biên độ cùng ý với log-ratio.** Khác ở chỗ #9 lấy tỷ số lực mode, còn đề tài lấy tỷ số gia tốc đo tại hai điểm.
- **Dự đoán cho H1** (suy luận của nhóm, không phải kết luận của bài): tải lệch làm dạng mode lệch nên có thể làm log-ratio dịch nhiều hơn tải cân đối. P01 kiểm được điều này.
- **Khác về đối tượng:**
    - Dầm 1D, không phải khung kệ.
    - Giải ngược trên PC, không nhúng.
    - Khối lượng đổi trong lúc đo, còn đề tài đổi tải giữa các khối.

**Việc cần rà soát**
- [ ] Mở toàn văn: danh sách tác giả đầy đủ, loại cảm biến, tần số lấy mẫu, sai số định vị bằng số.
- [ ] Xác nhận điều kiện "tham số đã biết" trong phần phương pháp.
- [ ] Mở thử link đã sửa ở dòng 9; thống nhất cách ghi `fulltext_status` (xem mục 4.1, 4.2).

### #10 – Seno & Aliabadi (2019): định vị va chạm với đầu va có độ cứng khác nhau

- **Thông tin:** Seno A.H., Aliabadi M.H.F. *Impact Localisation in Composite Plates of Different Stiffness Impactors under Simulated Environmental and Operational Conditions.* Sensors 19(17):3659. https://doi.org/10.3390/s19173659. Có bản đính chính tháng 11/2020.
- **Mức đọc:** TV (HTML). Các bảng tham số dạng ảnh chưa đọc được.

**Nội dung chính**
- Hai tấm M21/T800s (phẳng 200 × 290 mm, cong 290 × 285 mm), 6 PZT, lấy mẫu 2 MS/s.
- Các điều kiện thay đổi: độ cao thả, góc 45°, khối lượng đầu va 100 → 200 g, nhiệt độ, đầu thép hoặc silicone, nhiễu rung mô phỏng bằng MATLAB.
- Phương pháp:
    - ToA tính bằng STA/LTA + AIC; thêm đặc trưng tỷ số biên độ nhỏ nhất giữa các cảm biến.
    - Định vị bằng cơ sở dữ liệu tham chiếu (lân cận gần nhất) trên lưới nội suy bicubic.
    - Kết quả trung bình theo các tổ hợp 5 cảm biến. Baseline là ANN 12 nơ-ron.
- Chỉ hiệu chỉnh trên trường hợp chuẩn F1/C1; kiểm tra trên 105 (tấm phẳng) và 75 (tấm cong) lần va.

**Số liệu cần đối chiếu** (sai số ở xác suất phát hiện 90%)
- Va cứng: 11,85–18,61 mm (ANN 10,29–12,46 mm).
- Va mềm: 26,18–45,48 mm (ANN 167,31–918,33 mm).

**Liên hệ RACK V2:** khuôn mẫu cho thiết kế "hiệu chỉnh trên một trường hợp chuẩn rồi thử nhiều điều kiện khác". Bài cho thấy lân cận gần nhất giữ sai số bị chặn khi dữ liệu ra ngoài phân phối, còn ANN thì không; điều này ủng hộ việc chọn nearest centroid. Lưu ý khối lượng thay đổi ở đây là của đầu va, không phải tải trên tấm.

**Việc cần rà soát**
- [ ] Đọc các bảng dạng ảnh (Bảng 1–3, 5) để biết điều kiện của F1–F9 và C1–C6.
- [ ] Đọc bản đính chính 2020, xem có thay đổi số liệu nào không.
- [ ] Đối chiếu số liệu sai số ở trên.

### #11 – Katsidimas et al. (2023): định vị va chạm bằng TinyML trên MCU

- **Thông tin:** Katsidimas I., Kostopoulos V., Kotzakolios T., Nikoletseas S.E., Panagiotou S.H., Tsakonas C. *An Impact Localization Solution Using Embedded Intelligence: Methodology and Experimental Verification via a Resource-Constrained IoT Device.* Sensors 23(2):896. https://doi.org/10.3390/s23020896
- **Mức đọc:** TV (HTML). Bảng accuracy từng mô hình chưa đọc được.

**Nội dung chính**
- Tấm PMMA 300 × 300 × 4 mm, 4 PZT ở góc; bi thép 3,53 g thả từ 10–20 cm.
- ADC 100 kHz, 5000 mẫu mỗi kênh; 771 lần va ở 159 điểm; dữ liệu công khai trên Zenodo (bản ghi 7199346).
- Phần cứng là Arduino Nano 33 BLE (nRF52840). Tác giả loại ESP32 (chỉ lấy mẫu khoảng 20 kHz) và STM32 F303RE (thiếu bộ nhớ).
- Đặc trưng: 5 đặc trưng thống kê mỗi kênh (max tuyệt đối, min, độ lệch chuẩn, kurtosis, skewness), tổng 20.
- Mô hình chọn là Random Forest 30 cây, sâu 8; so với Q-SNN, XGBoost, SVM.

**Số liệu cần đối chiếu**
- RF đạt khoảng 93–98% với 12, 21 hoặc 32 vùng.
- Độ trễ khoảng 333 ms, kể cả tính đặc trưng.
- Flash 78–88 KB; RAM khoảng 162 KB.
- Số liệu điện năng ghi bằng mAh, đơn vị không hợp lý, không nên trích.

**Liên hệ RACK V2:** mốc so sánh cho RQ3. Đề tài nên báo cùng bộ chỉ số (Flash, RAM, độ trễ kể cả tính đặc trưng). RF có thể làm baseline "ML mạnh hơn" bên cạnh nearest centroid.

**Việc cần rà soát**
- [ ] Tìm bảng accuracy từng mô hình.
- [ ] Đối chiếu Flash/RAM/độ trễ và mục điện năng.

### #12 – Ramaut et al. (2025): định vị va chạm trên xe nâng bằng IMU không dây (arXiv)

- **Thông tin:** Ramaut, Buyle, Cappelle, Van der Perre. *Low-Power Impact Detection and Localization on Forklifts Using Wireless IMU Sensors.* arXiv 2509.04096 (04/09/2025). https://arxiv.org/abs/2509.04096
- **Mức đọc:** TV (PDF preprint); chưa rõ nơi đăng chính thức.

**Nội dung chính**
- 2 nút tự thiết kế, mỗi nút gồm IMU ICM-20948 + nRF52832 (BLE), lấy mẫu 100 Hz, ±8 g. Một nút ở đầu, một nút ở đuôi xe Still RX20-20.
- Phát hiện: sự kiện bắt đầu khi gia tốc tổng trung bình vượt 5 m/s², kết thúc khi dưới 1 m/s².
- Định vị: chọn nút có đỉnh a_y lớn nhất, dùng dấu của a_y để biết bên trái hay phải, ra 4 vùng.
- Kết quả:
    - Va trung bình và mạnh định vị đúng; va rất nhẹ và nhẹ bị bỏ sót.
    - Chỉ thử 5 va mỗi góc, ở 2 góc sau.
- Năng lượng: ngủ 82,4 µW, hoạt động 27,2 mW. Pin 15 Wh dùng được khoảng 8,8 năm ở 720 lần kích hoạt mỗi ngày.
- Hạn chế tác giả tự nêu: ngưỡng chỉnh trên một xe ở một địa điểm; IMU mất tới 20 ms để thức.

**Liên hệ RACK V2**
- **Gần nhất về phương pháp**, vì cũng so đỉnh giữa 2 cảm biến.
- **Ngưỡng hiệu chỉnh một nơi chưa được kiểm tra tổng quát**, đúng vấn đề của H1.
- **Độ trễ thức 20 ms** cho thấy cần bộ đệm vòng DMA chạy liên tục để giữ được 20 ms trước trigger.

**Việc cần rà soát**
- [ ] Kiểm bài đã đăng chính thức ở đâu chưa.
- [ ] Đối chiếu ngưỡng 5 và 1 m/s², số lần thử, số liệu năng lượng.

### #13 – Humer et al. (2025): GRU, độ dài cửa sổ và số cảm biến (arXiv)

- **Thông tin:** *Localization of Impacts on Thin-Walled Structures by Recurrent Neural Networks.* arXiv 2505.08362. https://arxiv.org/abs/2505.08362
- **Mức đọc:** TV phần thân bài (bản đọc được thiếu phần tóm tắt); chưa rõ nơi đăng.

**Nội dung chính**
- Tấm nhôm 904 × 902 × 2 mm, 8 miếng piezo PI P-876.SP1 (4 ở góc, 4 giữa cạnh).
- Lấy mẫu 1 MHz trên NI USB-6366, hạ xuống 250 kHz.
- 5000 lần va bi thép từ 200 mm, điểm va do robot UR10 đặt; chia 4000 / 500 / 500.
- Mô hình: một lớp GRU (kích thước ẩn 32, hoặc 64 khi dùng 8 cảm biến), dự đoán liên tục theo thời gian.

**Số liệu cần đối chiếu** (sai số vị trí trung bình trên tập test)

| Số cảm biến | 5 ms | 10 ms | 20 ms |
| --- | --- | --- | --- |
| 2 | 9,15 mm | 7,81 mm | 6,42 mm |
| 4 | 8,03 mm | 6,11 mm | 5,84 mm |
| 8 | 8,11 mm | 5,90 mm | 5,81 mm |

**Liên hệ RACK V2**
- **Nguồn duy nhất so độ dài cửa sổ.** Cửa sổ dài luôn tốt hơn: với 2 cảm biến, cửa sổ 5 ms sai hơn 20 ms khoảng 43%. Đây là bằng chứng ngược chiều H2, dù làm khi tải không đổi.
- **Ủng hộ giả định "2 kênh là đủ".**
- **Không chuyển thẳng con số sang kệ.** Ở đây là sóng lan truyền lấy mẫu 250 kHz, còn kệ dao động tần số thấp và MCU lấy mẫu khoảng 8 kHz.

**Việc cần rà soát**
- [ ] Ghi đủ tên tác giả và phần tóm tắt.
- [ ] Kiểm nơi đăng chính thức.
- [ ] Đối chiếu bảng sai số.

### #14 – Chiominto et al. (2026): độ lặp lại của phân loại vùng va chạm

- **Thông tin:** *A Procedure for Performing Reproducibility Assessment of the Accuracy of Impact Area Classification for SHM in Aerospace Structures.* Instruments 10(1):6 (26/01/2026). https://doi.org/10.3390/instruments10010006
- **Mức đọc:** TV (HTML).

**Nội dung chính**
- Tấm nhôm 1000 × 1000 × 1,5 mm, 4 PZT ở bốn góc một hình vuông 500 mm, lưới 437 điểm va.
- Đầu va: bi thép 8,3 g và bi chì 3,6 g, thả từ 330 mm; lấy mẫu 5 MHz.
- Đặc trưng: 6 ΔToF tính bằng CC, CWT hoặc STFT. Chia tấm thành 9 vùng (3 × 3). Phân loại bằng các bộ kiểu KNN hoặc cây tăng cường, chia 80/20, kiểm định chéo 5 lần.

**Số liệu cần đối chiếu**
- Trong cùng phòng thí nghiệm: CC 93,7%, CWT 98,0%, STFT 85,7%.
- Liên phòng (167 tín hiệu từ phòng khác, thiết bị khác, khối lượng bi khác): CC 94,6%, CWT 94,6%, STFT 79,6%.
- Liên phòng nhưng chỉ dùng một nửa điểm huấn luyện: CC 79,6%, CWT 86,2%.

**Liên hệ RACK V2**
- **Bài phân loại theo vùng gần nhất** với cách tiếp cận của đề tài.
- **Phép thử liên phòng chính là tập kiểm tra độc lập** mà #1 thiếu. P02 với các khối tải độc lập đi đúng hướng này.
- **Bớt dữ liệu hiệu chỉnh làm độ chính xác tụt 8–15 điểm %** khi điều kiện thay đổi. Đây là cảnh báo cho cách "hiệu chỉnh một lần".

**Việc cần rà soát**
- [ ] Ghi đủ tên tác giả.
- [ ] Đối chiếu các con số accuracy và tên bộ phân loại.

### #15 – Bernuzzi, Pellegrino & Simoncelli (2021): đặc tính động của kệ thép

- **Thông tin:** *Characterization of Existing Steel Racks via Dynamic Identification.* Buildings 11(12):603. https://doi.org/10.3390/buildings11120603
- **Mức đọc:** TV (HTML).

**Nội dung chính**
- Kệ thép S355 cho hàng nhẹ; tải 1 kN mỗi cặp thanh ngang (mô phỏng bằng gạch). Bài ghi không nhất quán là 2 hay 3 khoang.
- Kích thích không phải rung môi trường: hai búa 0,3 kg gắn ở đỉnh kệ, rơi từ 250 mm.
- Đo bằng gia tốc kế PCB-393A03, lấy mẫu 6400 Hz; tách mode bằng FDD.

**Số liệu cần đối chiếu**
- Mode dọc lối đi 1,47 Hz (mode thứ hai 5,01 Hz); mode ngang lối đi 3,38 Hz; độ cản dưới 5%.
- Hiệu chỉnh mô hình FE: độ cứng mối nối 1,20×10⁷ Nmm/rad, chân đế 2,4×10⁶ Nmm/rad; sai số tần số dưới 3%.

**Liên hệ RACK V2**
- Nền tảng về khối lượng, độ cứng, độ cản và vai trò của mối nối.
- Chu kỳ dao động tổng thể khoảng 0,3–0,7 s, dài hơn nhiều so với cửa sổ 100 ms. Nếu mô hình kệ V lỗ cũng vậy, khác biệt giữa cửa sổ 5, 20 và 100 ms nằm ở rung cục bộ. Nên xin thầy thu vài bản ghi dài 1–2 s trong bước kiểm tra thiết bị để đo tần số thật của mô hình.
- Lập luận f ∝ √(k/m) là suy luận của nhóm, không phải kết quả của bài này.

**Việc cần rà soát**
- [ ] Xác định số khoang (2 hay 3).
- [ ] Đối chiếu tần số và cách kích thích (búa rơi).
- [ ] Kiểm bài có khảo sát ảnh hưởng của tải không.

### #16 – US9633539B2 / US9383275B2: Collision sensor assembly (Sentry Protection)

- **Thông tin:** https://patents.google.com/patent/US9633539. Ưu tiên 06/06/2013; US9633539B2 cấp 25/04/2017. Google ghi còn hiệu lực đến 2034; họ bằng này có tranh chấp. US9875636B2 là bản tiếp nối.
- **Mức đọc:** BSC.

**Nội dung chính**
- Phần mô tả liệt kê nhiều loại cảm biến (gia tốc kế, strain gauge, laser, tiệm cận, rung…); có thể đặt một cảm biến trên mỗi chân kệ.
- **Claim 1:** vỏ gắn tháo được lên kệ, cảm biến phát hiện va chạm, bộ xử lý trong vỏ, bộ tạo cảnh báo ra ngoài.
- **Claim 13:** cảnh báo kèm vị trí tương đối của va chạm (chiều cao, vị trí trong nhà kho hoặc điểm tiếp xúc).
- Cách cảnh báo: đèn giữ sáng tới khi kiểm tra, email/SMS ghi tên kệ, còi, gửi dữ liệu tới hệ thống quản lý kho.

**Liên hệ RACK V2:** "báo vị trí va chạm trên kệ" đã được claim ở mức rộng. Đề tài nên nhấn vào phương pháp (tỷ số 2 kênh, hiệu chỉnh một lần, kiểm tra khi tải đổi), không nhấn vào ý tưởng.

**Việc cần rà soát**
- [ ] Đọc claim 1 và claim 13.
- [ ] Ghi khác biệt giữa US9383275B2 và US9633539B2.

### #17 – Kundu (2014): tổng quan định vị nguồn âm

- **Thông tin:** Kundu T. *Acoustic source localization.* Ultrasonics. https://doi.org/10.1016/j.ultras.2013.06.009
- **Mức đọc:** TT (trang của ĐH Arizona); trang Elsevier không mở được.

**Nội dung chính**
- So sánh ưu nhược điểm của các kỹ thuật định vị nguồn âm, chủ yếu dùng sóng Lamb trong tấm.
- Các kỹ thuật được chia theo ba tiêu chí:
    - dùng cho vật liệu đẳng hướng hay cả dị hướng;
    - cần hay không cần biết vận tốc sóng;
    - cần hay không cần thời điểm sóng đến chính xác.
- Tác giả nhận xét các bài giới thiệu kỹ thuật mới thường bỏ qua hạn chế của chính kỹ thuật đó.

**Liên hệ RACK V2:** không lập luận "bỏ TDOA vì cần biết vận tốc sóng", vì bài này có kỹ thuật không cần vận tốc. Lý do thật nên là:
- MCU lấy mẫu thấp (8 kHz: hai mẫu cách nhau 125 µs, trong thời gian đó sóng dọc trong thép đi khoảng 0,6 m);
- kệ có nhiều mối nối;
- đáp ứng của kệ là dao động kết cấu, không phải sóng Lamb.

**Việc cần rà soát**
- [ ] Ghi số tập/trang Ultrasonics.
- [ ] Đọc phần kết luận khuyến nghị.
- [ ] Kiểm `fulltext_status` dòng 17 đã sửa thành "Chỉ tóm tắt" (xem mục 4.1).

---

## 4. Kiểm tra `literature.csv` (bản 10/12/2026)

`search_date` đã được TV1 sửa lại ngày 10/12/2026: dòng 1–9 là 2026-12-04, dòng 10–17 là 2026-12-08.

### 4.1. Lỗi gõ đã sửa ngày 10/12/2026 (TV2 kiểm lại)

| Dòng (id) | Cột | Trước | Sau |
| --- | --- | --- | --- |
| 5 | `doi_url` | `…opara.zih.tu-dresden.de/hanhttps://opara.zih.tu-dresden.de/handle/123456789/718` (link lặp, hỏng) | `…; dữ liệu https://opara.zih.tu-dresden.de/handle/123456789/718` |
| 9 | `doi_url` | `…/science/article/piii/S0263224125001472` | `…/science/article/pii/S0263224125001472` |
| 9 | `fulltext_status` | `ScienceDirectdo` | `ScienceDirect` |
| 17 | `fulltext_status` | `ScienceDirectdo` | `Chỉ tóm tắt` — bài này chỉ đọc tóm tắt trên trang ĐH Arizona, không đọc trên ScienceDirect |

### 4.2. Điểm còn để ngỏ (TV1 và TV2 thống nhất)

| Dòng (id) | Cột | Đang ghi | Đề xuất |
| --- | --- | --- | --- |
| 4, 9 | `fulltext_status` | `ScienceDirect` | Ghi rõ `Ảnh chụp trang ScienceDirect (tóm tắt, mở đầu, trích đoạn)`, vì chưa phải toàn văn |
| 3, 4, 5, 9, 17 | `decision` | `Giữ` (hoặc `Giữ (...)`) | Thêm `; chưa xác minh`. Hướng dẫn mục 2 yêu cầu ghi "chưa xác minh" khi không mở được toàn văn |
| 2, 12, 13 | `decision` | `Giữ` | Nên thêm `; chưa xác minh bản tạp chí / nơi đăng` |
| 1–9 | `query` | Đã bỏ chữ "(tài liệu giao)" | Không bắt buộc, nhưng nên ghi lại để phân biệt 9 tài liệu được giao (04/12) với nguồn nhóm tự tìm (08/12) |

---

## 5. Đề xuất chỉnh bảng tổng quan mục 2 của đề cương (cần TV2 đồng ý)

| Dòng trong đề cương | Đang ghi | Đề xuất |
| --- | --- | --- |
| [1] | Chọn đối chứng tỷ số hai kênh | Giữ. Thêm: tác giả định vị bằng strain gauge; va búa không tái hiện va xe nâng; tải cố định; tái tính chỉ dùng xung 1–3 trong 5 xung. |
| [2], [3] | Đối chiếu phương pháp ít cảm biến và cửa sổ tín hiệu sớm | Cả hai không xét cửa sổ sớm. Đổi thành: [2] hiệu chỉnh một tham chiếu rồi thử điều kiện mới, sai số tăng gấp đôi khi bớt từ 5 xuống 4 cảm biến; [3] động cơ ít cảm biến, tốc độ thấp. Chuyển ý cửa sổ sớm sang #13. |
| [4], [5] | Tham khảo ảnh hưởng tải; phân biệt hư hỏng với điểm kích thích | Giữ. Ghi rõ [4] huấn luyện trên nhiều mức điều kiện biên và "hư hỏng" là khối lượng nhỏ gắn thêm; [5] chỉ có rung môi trường. |
| [6]–[8] | Không tuyên bố hệ thống cảnh báo kệ là mới | Giữ. Thêm: báo vị trí va chạm đã có ở claim 13 của US9633539B2 và claim 12 của EP4653377A1; [8] đo biến dạng tĩnh. |
| [9] | Kiểm tra phạm vi tải và điều kiện phương pháp | Đổi thành: định vị tải trên dầm đổi khối lượng khi biết trước tham số; dùng để viết hẹp khoảng trống. |
| Mục 7 | 9 nguồn | Thêm #10–#16 (và #17 nếu cần). Bổ sung tác giả cho [2], [3], [5], [9]; tên tạp chí cho [2], [5], [9]; dùng DOI cho [9]. |

---

## 6. Xác nhận rà soát

| Hạng mục | Đạt / Chưa đạt | Ghi chú của người rà soát |
| --- | --- | --- |
| Đã mở link gốc của cả 17 nguồn | | |
| Số liệu trong mục 3 khớp nguồn gốc | | |
| `fulltext_status` và `decision` phản ánh đúng mức đọc | | |
| Đã kiểm 4 ô sửa ở mục 4.1; thống nhất các điểm ở mục 4.2 | | |
| Đồng ý / không đồng ý các đề xuất ở mục 5 | | |
| Câu khoảng trống ở mục 1 có căn cứ | | |

- **Người rà soát:** ............................................ **Ngày:** ....../....../2026
- **Người lập xác nhận đã sửa theo góp ý:** ............................................ **Ngày:** ....../....../2026
