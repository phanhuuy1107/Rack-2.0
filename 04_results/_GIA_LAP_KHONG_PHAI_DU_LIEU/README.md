# ⚠ GIẢ LẬP – KHÔNG PHẢI DỮ LIỆU THỰC NGHIỆM CỦA NHÓM

Toàn bộ thư mục này sinh ngày 31/12/2026 bằng `python 02_code/tools/selftest_pipeline.py --keep <thư mục tạm>`
từ **tín hiệu tổng hợp** (zone → tỷ số biên độ, tải → thành phần muộn) và **MCU giả lập** (khung 960 mẫu, cố ý chèn lỗi clipping/mất mẫu/Δt lệch ở T002–T004).
Mục đích duy nhất: minh họa định dạng đầu ra của bộ công cụ (biểu đồ 3 tải, tham số cA/cM/cB, B\*/M\*, bảng cặp, ca lỗi, log thu).

- KHÔNG đưa số liệu, biểu đồ hay ca lỗi ở đây vào báo cáo, slide hoặc `protocol_lock.csv`.
- Số liệu P01 thật sẽ nằm ở `03_raw/P01/` và kết quả ở `04_results/P01/` (do `run_p01_pipeline.py` tạo) sau khi đo.
- 126 lượt trong `03_raw/P01/trials.csv` vẫn PENDING; repo chưa có tín hiệu đo nào.

| Thư mục/tệp | Nội dung (giả lập) |
|---|---|
| `bieu_do/` | accuracy theo 3 tải, ma trận nhầm từng tải (có FAIL), phân bố r với cA/cM/cB – SVG |
| `tham_so/` | `params_cA_cM_cB.csv`, `features_r.csv`, `feature_shift.csv`, `centroids.h`, manifest |
| `chon_B_M/` | bảng 4 phương pháp + đề xuất B\*/M\* |
| `doi_chung/` | bảng cặp B1 vs M1, ma trận nhầm |
| `ca_loi/` | `ca_loi.csv`, tóm tắt, 3 dạng sóng mẫu |
| `pipeline_GIA_LAP.log`, `capture_GIA_LAP.log` | log chạy pipeline và log tool thu với MCU giả lập |
