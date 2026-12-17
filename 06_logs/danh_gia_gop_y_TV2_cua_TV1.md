# Đánh giá góp ý rà soát G0 của TV2 (gop_y_TV2.md, 11/12/2026)

Lập 13/12/2026. Đối chiếu với gói `RACK_V2_ra_soat_TV2_20261210` (bản TV1 gửi 10/12) và bộ khung `RACK_RETURN` trong thư mục dự án.

## 1. Kết luận nhanh

TV2 đồng ý toàn bộ: 4 điểm mục 4.2 và 6/6 đề xuất mục 5. Phần chạy lại mã và SHA256 đầy đủ, khớp kỳ vọng. Phần rà nguồn mới làm sâu ở #1 (một ô số liệu) và phần thông tin tác giả; còn 3 việc nên nhờ TV2 bổ sung trước khi TV1 ký dòng "đã sửa theo góp ý" (mục 4 dưới đây).

## 2. Điểm đã kiểm lại và thấy đúng

| Điểm TV2 nêu | Kiểm lại |
| --- | --- |
| 5/5 tệp gói khớp `SHA256SUMS.txt` | Đúng, chạy lại `sha256sum -c` trên gói: 5/5 OK |
| Self-test 4 script, hash `published_reanalysis.csv` = `52A1EF34…A51E` | Khớp kỳ vọng ở `00_DOC_TRUOC.md`; `audit_p01` exit=1 là đúng (126 lượt chưa thu) |
| Tỷ lệ va búa / xe nâng ở [1] khoảng 16–24 lần | Đúng: 38,7/2,4 = 16,1; 38/2,4 = 15,8; 34,5/1,5 = 23; 36,1/1,5 = 24,1 |
| Số [n] trong `Ket_luan…md` khớp `id` CSV | Đúng |
| 4 ô sửa ở mục 4.1 | Đúng, đã có trong `literature.csv` 10/12 |
| Tác giả #12, #13 | Khớp trang arXiv 2509.04096 và 2505.08362 (kiểm 13/12) |
| Bộ đệm đôi ~7,68 KB | Đúng nếu 2 kênh × 8 kHz × 120 ms × 2 byte = 3 840 B, nhân đôi = 7 680 B. STM32F103C8T6 có 20 KB RAM |

## 3. Điểm cần lưu ý

1. **Ô "Đã mở link gốc cả 17 nguồn" ghi Đạt nhưng chưa có bằng chứng cho từng nguồn.** Góp ý chỉ nói rõ #1, #4, #6, #7, #10–#16. Chưa thấy ghi gì về nội dung #2, #3, #5, #8, #9, #17; không có ghi chú `> TV2:` dưới nguồn và các ô "Việc cần rà soát" chưa được đánh dấu như mục 0 yêu cầu.
2. **#1 chưa kiểm ô quan trọng nhất:** xung 1/2/3 có đúng va vào cột cảm biến A / cột kề / cột cảm biến B không. Kết quả 12/12 của `check_published.py` dựa vào cách gán này. TV2 mới đối chiếu một ô (10,2 ở xung 3 so với 15,6 ở xung 5); 11 cặp a/b còn lại chưa thấy ghi đã đối chiếu Bảng 2–5. Con số lực 479 N / 516 N là theo TV2, chưa kiểm lại.
3. **#12 "đã được chấp nhận đăng tại IEEE Sensors":** trang arXiv không ghi nơi đăng. Cần TV2 gửi link. Lưu ý IEEE Sensors là hội nghị, khác tạp chí IEEE Sensors Journal. Bản nháp CSV vẫn giữ "chưa xác minh bản tạp chí / nơi đăng".
4. **#4 tác giả (Aravanis, Sakellariou, Fassois):** chưa tìm được trang xác nhận; bản nháp ghi kèm "theo TV2, chưa đối chiếu toàn văn".
5. **#5 mức khối lượng:** `Ket_luan` ghi 2,6–19,9 kg; bản CSV cũ trong thư mục dự án ghi 1,1–19,9 kg. Ô "kiểm có mức 1,1 kg không (Datasheet.pdf)" chưa ai làm.
6. **Góc nhìn phần cứng (mục 6 của TV2) hợp lý** nhưng là quyết định thiết kế, không phải kết quả tài liệu: trục đo +Y, Dual ADC + DMA vòng giữ pre-trigger 20 ms, chọn STM32F103C8T6, thu thêm bản ghi 1–2 s ở G1. Nên ghi vào `BOM.csv` / `protocol_lock.csv` / `equipment.csv` (hiện còn trống) để khóa ở G1, không đưa vào `literature.csv`.

## 4. Nên nhờ TV2 bổ sung

1. Ghi `> TV2:` ngắn dưới từng nguồn #2, #3, #5, #8, #9, #17 (đã mở gì, mức đọc), hoặc sửa ô mục 6 thành "Đạt một phần".
2. Kiểm hình bố trí ở [1] cho cách gán xung 1/2/3 → A/M/B, và 12 cặp a/b với Bảng 2–5.
3. Gửi link xác nhận #12 được nhận đăng (nếu có).

## 5. Việc của TV1 sau góp ý

- [x] Áp 4 điểm mục 4.2 vào `literature.csv` → bản nháp `literature_20261213_sau_gop_y_TV2.csv` (cùng thư mục). Chỉ đổi 12 dòng: `query` dòng 1–9 thêm "(tài liệu giao)"; `fulltext_status` 4, 9; `decision` 2, 3, 4, 5, 9, 12, 13, 17; `title` 4, 12, 13 thêm tác giả. Các ô khác giữ nguyên từng byte.
- [ ] Chép bản CSV mới vào `RACK_RETURN/00_protocol/literature.csv` (bản trong thư mục dự án hiện vẫn là bản 08/12, cũ hơn bản 10/12).
- [x] Sửa bảng tổng quan mục 2 và mục 7 của đề cương theo 6 đề xuất (13/12): `01_De_cuong_RACK_V2_20261213_theo_doi_sua.docx` (có vết sửa) và `..._ban_sach.docx`. Thêm dòng [10]–[16] vào bảng; chưa đưa [17]. Còn tô vàng: initial "S." của Casciati [5], "và cộng sự" ở [9].
- [ ] Ký dòng "Người lập xác nhận đã sửa theo góp ý" sau khi xong.
