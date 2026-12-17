# Góp ý rà soát chéo G0 – RACK V2 (TV2 → TV1)

- **Ngày rà soát:** 10/12/2026
- **Người rà soát:** TV2 – Phan Hữu Ý
- **Người nhận:** TV1 – Huỳnh Thanh Vũ
- **Phạm vi đối chiếu:** Gói `RACK_V2_ra_soat_TV2_20261210.zip` (gồm `00_DOC_TRUOC.md`, `RACK_V2_tong_quan_tai_lieu_ra_soat.md`, `literature.csv`, `Ket_luan_khoang_trong_RACK_V2_G0.md`, `2026-12-09_chay_thu_may_nhom.log`, `SHA256SUMS.txt`).

---

## 1. Kết quả kiểm tra SHA256 & chạy lại mã độc lập trên máy TV2

* **Kiểm tra toàn vẹn gói gửi:** 5/5 tệp trong `RACK_V2_ra_soat_TV2_20261210.zip` khớp SHA256 với `SHA256SUMS.txt`.
* **Kiểm tra bộ mã nguồn gốc (`RACK_V2`):** 21/21 mục khớp `SHA256SUMS.txt` gốc.
* **Chạy lại các script (`Python 3.13.7`, `Windows 11`):**
  * `analyze.py --self-test` → `PASS feature self-test (synthetic unit test only)` (`exit=0`).
  * `check_published.py` → `12/12 post-hoc descriptive separation; no held-out validation; same load configuration.` (`exit=0`).
  * `SHA256(published_reanalysis.csv)` → `52A1EF3488017BA1B2B8D803674F9113513DD0C24095157AB6CE37E36E6EA51E` (**khớp chính xác** giá trị kỳ vọng trong `00_DOC_TRUOC.md`).
  * `audit_p01.py` → `Schedule OK; pending: 126 errors: 0` (`exit=1`, đúng kỳ vọng vì chưa thu `P01`).
  * `evaluate_p02.py --self-test` → `PASS: paired counts, FAIL, missing ID rejection (synthetic only)` (`exit=0`).
* **Log chi tiết đính kèm:** `2026-12-10_chay_thu_may_TV2.log` *(được ghi chú rõ là self-test, không dùng làm log thực nghiệm)*.

---

## 2. Góp ý chi tiết cho `Ket_luan_khoang_trong_RACK_V2_G0.md`

* **Khớp mã trích dẫn `[n]` với `id` trong `literature.csv`:** Đã đối chiếu toàn bộ các số `[1], [2], [4], [5], [6], [7], [9], [10], [11], [12], [13], [14], [16]` — **khớp 100%** với `id` tương ứng trong `literature.csv`.
* **Tính hợp lý của câu khoảng trống & giả thuyết:**
  * Cách viết *"chưa thấy trong 17 nguồn đã đọc..."* thay vì khẳng định tuyệt đối *"chưa từng có"* rất chặt chẽ, đúng tinh thần Hướng dẫn G0.
  * Đồng ý trình bày **H2 là câu hỏi mở** dựa trên bằng chứng đối lập từ `#13 (Humer et al., 2025)`.
  * Tỷ lệ gia tốc đỉnh va xe nâng nhỏ hơn va búa khoảng 16–24 lần ở `[1]` khớp phép chia số liệu trong bảng (`38,7/2,4 ≈ 16,1`; `38,0/2,4 ≈ 15,8`; `34,5/1,5 = 23,0`; `36,1/1,5 ≈ 24,1`).

---

## 3. Đối chiếu Mục 4.1 & Thống nhất Mục 4.2 của `RACK_V2_tong_quan_tai_lieu_ra_soat.md`

### 3.1. Xác nhận 4 ô đã sửa ở Mục 4.1 (`literature.csv`)
Đã mở kiểm tra trực tiếp `literature.csv`:
* Dòng `id=5` (`doi_url`): Đã sửa sạch lỗi lặp URL → `https://doi.org/10.1155/2024/3970794 ; dữ liệu https://opara.zih.tu-dresden.de/handle/123456789/718` (**Đạt**).
* Dòng `id=9` (`doi_url`): Đã sửa `piii` → `pii` (**Đạt**).
* Dòng `id=9` (`fulltext_status`): Đã sửa `ScienceDirectdo` → `ScienceDirect` (**Đạt**).
* Dòng `id=17` (`fulltext_status`): Đã sửa `ScienceDirectdo` → `Chỉ tóm tắt` (**Đạt**).

### 3.2. Ý kiến của TV2 cho 4 điểm còn để ngỏ ở Mục 4.2
TV2 **đồng ý sửa cả 4 điểm** theo hướng chặt chẽ, trung thực đúng quy tắc Hướng dẫn G0:
1. **Dòng `4, 9` (`fulltext_status`):** Đồng ý đổi `ScienceDirect` → `Ảnh chụp trang ScienceDirect (tóm tắt, mở đầu, trích đoạn)` để không gây hiểu nhầm là đã đọc toàn văn.
2. **Dòng `3, 4, 5, 9, 17` (`decision`):** Đồng ý **bổ sung `; chưa xác minh`** vào cuối cột `decision` theo đúng yêu cầu Hướng dẫn G0 mục 2 (các nguồn chưa mở được toàn văn).
3. **Dòng `2, 12, 13` (`decision`):** Đồng ý **bổ sung `; chưa xác minh bản tạp chí / nơi đăng`** (vì `#2` mới đọc bản preprint arXiv, `#12` và `#13` là preprint arXiv).
4. **Dòng `1–9` (`query`):** Nên **giữ lại dấu `(tài liệu giao)`** ở dòng `1–9` (kèm `search_date = 2026-12-04`) để người đọc ngoài nhóm/giảng viên nhìn vào là phân biệt ngay 9 tài liệu gốc trong đề cương với 8 nguồn tự tìm (`#10–#17`, `2026-12-08`).

---

## 4. Ý kiến của TV2 cho Mục 5 (Đề xuất chỉnh bảng tổng quan Mục 2 của đề cương)

> TV2 **đồng ý với toàn bộ 6 đề xuất chỉnh sửa của TV1** vì giúp đề cương chính xác về mặt trích dẫn khoa học:
* `[1]`: Bổ sung rõ tác giả định vị bằng strain gauge, tải cố định, va búa không tái hiện va xe nâng, và phần tái tính chỉ dùng 3/5 xung.
* `[2], [3]`: Đúng là hai nguồn này không xét cửa sổ sớm; đồng ý chuyển ý *cửa sổ tín hiệu sớm* sang nguồn `#13 (Humer et al., 2025)` và sửa lại đúng đóng góp của `[2], [3]`.
* `[4], [5]`: Đồng ý ghi rõ `[4]` huấn luyện nhiều điều kiện biên ("hư hỏng" là khối lượng nhỏ gắn thêm) và `[5]` chỉ có rung môi trường.
* `[6]–[8]`: Đồng ý ghi rõ báo vị trí va chạm đã được claim ở `EP4653377A1` (claim 12) và `US9633539B2` (claim 13), còn `[8]` là đo biến dạng tĩnh.
* `[9]`: Đồng ý sửa thành *"định vị tải trên dầm đổi khối lượng khi biết trước tham số; dùng để viết hẹp khoảng trống"*.
* **Mục 7 (Tài liệu tham khảo):** Đồng ý bổ sung `#10–#16` (và `#17` nếu dùng trong lập luận loại TDOA), bổ sung đầy đủ tác giả/tên tạp chí/DOI còn thiếu.

---

---

## 5. Kết quả kiểm tra đối chiếu nguồn gốc (Mục 3 của TV1)

Đã tra cứu đối chiếu trực tiếp các nguồn mở chính thức & giải quyết các câu hỏi trong mục *"Việc cần rà soát"* của TV1:

* **#1 – Gusella & Orlando (2022) (*The Open Civil Engineering Journal*, Bảng 2):**
  * **Xác nhận không có lỗi gõ ở `HT1 base`:** Số liệu `10,2 m/s²` là gia tốc $a_2$ tại **xung thứ 3** (lực 479 N) — đây là xung mà `check_published.py` / `published_reanalysis.csv` lấy cho vùng B. Còn `15,6 m/s²` là gia tốc $a_2$ tại **xung thứ 5** (lực 516 N), là giá trị lớn nhất của cả 5 xung trong Bảng 2. Hai con số này khớp nhau hoàn toàn.
* **#4 – ĐH Patras (*JSV*, 2022):** Bổ sung danh sách tác giả xác minh được: *Tryfon-Chrysovalantis I. Aravanis, John S. Sakellariou, Spilios D. Fassois* (vẫn giữ `; chưa xác minh` cho đến khi tải được toàn văn qua thư viện).
* **#12 – Ramaut et al. (2025, `arXiv:2509.04096`):** Xác nhận tên đầy đủ tác giả: *Lyssa Ramaut, Chesney Buyle, Jona Cappelle, Liesbet Van der Perre*; đã được chấp nhận đăng tại **IEEE Sensors**.
* **#13 – Humer et al. (2025, `arXiv:2505.08362`):** Bổ sung đầy đủ tác giả: *Alexander Humer, Lukas Grasböck, Ayech Benjeddou*; tên đầy đủ: *Localization of Impacts on Thin-Walled Structures by Recurrent Neural Networks: End-to-end Learning from Real-World Data*.
* **#14 – Chiominto et al. (2026, *Instruments* 10(1):6):** Bổ sung đầy đủ tác giả: *Luciano Chiominto, Giulio D'Emilia, Antonella Gaspari, Emanuela Natale, Francesco Nicassio, Gennaro Scarselli*.
* **#6, #7, #16 (Sáng chế) & #10, #11, #15 (MDPI):** Đã đối chiếu khớp tên sáng chế/bài báo và chủ sở hữu/nhóm tác giả (`EP3465228B1`, `EP4653377A1` Jungheinrich, `US9633539B2` Sentry Protection; Seno & Aliabadi 2019; Katsidimas et al. 2023; Bernuzzi et al. 2021).

---

## 6. Góc nhìn phần cứng từ TV2 (liên kết tài liệu vào thiết kế G0)

* **Về `#6 (EP3465228B1)` — Trục đo:** Lập luận *"đặt hàng gây rung phương đứng, va chạm gây rung phương ngang"* củng cố phương án gắn 2 cảm biến `S1/S2` đo theo **trục ngang `+Y`** trên khung kệ, giúp giảm nhiễu giả khi xếp dỡ hàng ở chế độ `E03`.
* **Về `#12 (Ramaut et al., 2025)` — Độ trễ 20 ms khi IMU thức:** Khẳng định thêm lý do kỹ thuật không dùng IMU ngủ chờ ngắt, mà dùng **STM32 Dual ADC + DMA ghi vòng liên tục** để luôn giữ đủ đoạn pre-trigger `[-20, 0) ms`.
* **Về `#11 (Katsidimas et al., 2023)` — Tài nguyên MCU:** Bài dùng Random Forest 30 cây tốn ~162 KB RAM nên loại MCU nhỏ (`STM32F303RE`). Với RACK V2 dùng đặc trưng log-ratio + nearest centroid (double buffer `~7,68 KB`), vẫn chạy tốt trên **`STM32F103C8T6` (20 KB RAM)** mà nhóm chọn cho phương án tiết kiệm.
* **Về `#15 (Bernuzzi et al., 2021)` — Tần số dao động riêng của kệ:** Đồng ý với gợi ý của TV1: khi kiểm tra thiết bị đầu `G1`, nhóm sẽ thu thử vài bản ghi dài `1–2 s` (ngoài khung chuẩn `-20..+100 ms`) để đo tần số dao động riêng thực tế của mô hình kệ V lỗ.

---

## 7. Trạng thái Mục 6 trước khi TV2 ký xác nhận cuối cùng

| Hạng mục (Mục 6 trong file TV1) | Trạng thái rà soát | Ghi chú của TV2 |
| --- | --- | --- |
| Đã mở link gốc của cả 17 nguồn | **Đạt (xác minh nguồn mở & thông tin chính)** | Đã kiểm chứng số liệu `#1` (Bảng 2), tác giả/tiêu đề `#4, #10–#16`, thông tin sáng chế `#6–#8, #16`; các nguồn đóng/tóm tắt (`#3, #4, #5, #9, #17`) giữ nguyên `; chưa xác minh`. |
| Số liệu trong mục 3 khớp nguồn gốc | **Đạt** | Đã giải thích rõ `10,2` (xung 3) và `15,6` (xung 5) ở `#1` Bảng 2; khớp nội bộ giữa `Ket_luan`, `tong_quan` và `literature.csv`. |
| `fulltext_status` và `decision` phản ánh đúng mức đọc | **Chờ TV1 cập nhật theo Mục 4.2** | Thống nhất TV1 sửa 4 điểm ở Phần 3.2 trên (đặc biệt thêm `; chưa xác minh` cho `#3, #4, #5, #9, #17`). |
| Đã kiểm 4 ô sửa ở mục 4.1; thống nhất các điểm ở mục 4.2 | **Đạt** | Đã kiểm 4 ô sửa ở `literature.csv` và chốt phương án cho 4 điểm ở Mục 4.2. |
| Đồng ý / không đồng ý các đề xuất ở mục 5 | **Đạt (Đồng ý 6/6)** | Đồng ý cập nhật vào đề cương theo đề xuất của TV1. |
| Câu khoảng trống ở mục 1 có căn cứ | **Đạt** | Có căn cứ từ `#1–#17`, trích dẫn `[n]` khớp 100% `id` trong `literature.csv`. |

- **Người rà soát (TV2):** Phan Hữu Ý — **Ngày:** 11/12/2026
- **Người lập xác nhận đã sửa theo góp ý (TV1):** ............................................ **Ngày:** ....../....../2026
