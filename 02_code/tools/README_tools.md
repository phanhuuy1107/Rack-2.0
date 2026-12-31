# 02_code/tools – Bộ công cụ bổ sung RACK V2 (TV1)

Viết ngày 16/12/2026, cập nhật 29/12/2026 (khung 960 mẫu, kiểm Δt/clipping tức thì, chạy P01 một lệnh, biểu đồ 3 tải). Python ≥ 3.10, chỉ thư viện chuẩn (riêng `capture_pc_mcu.py` khi nối cổng thật cần `pyserial`).
**Không sửa** `P01/analyze.py`, `evaluate_p02.py`, `summarize.py`, `audit_p01.py` của gói gốc (SHA256 trong `02_code/SHA256SUMS.txt` giữ nguyên).
Các công cụ dưới đây nạp lại đúng hàm `features()` của `P01/analyze.py`, nên tham số và ca lỗi khớp với `results.csv`.

Chưa có dữ liệu đo của nhóm. Mọi kết quả trong `selftest_pipeline.py` là **giả lập**, tự xóa sau khi chạy, không dùng làm bằng chứng.

## Tệp

| Tệp | Việc | Khi nào dùng |
|---|---|---|
| `capture_pc_mcu.py` | Thu dữ liệu PC ← STM32 (USB-CDC/UART) theo lịch `trials.csv`: ARM, nhận khung 960 mẫu (nhị phân hoặc văn bản), **in ngay** Δt/fs/khoảng trống, clipping từng kênh, độ dài, và kết quả chạy `features()` của analyze.py; lưu khung gốc + `signals/Txxx.csv`, chỉ điền `status`/`note`, thêm dòng `run_metadata.csv`, ghi log. `--simulate --sim-faults` để tập nhận lỗi | G1 (P01), G3 (P02) |
| `run_p01_pipeline.py` | Một lệnh: audit_p01 → analyze → summarize (script gốc) → tham số → chọn B\*/M\* → bảng cặp → ca lỗi → biểu đồ; log vào `06_logs`. Dừng nếu audit còn PENDING | Sau khi thu đủ 126 lượt |
| `plot_p01.py` | Biểu đồ SVG theo 3 tải: accuracy 4 phương pháp, ma trận nhầm từng tải (giữ FAIL), phân bố r với cA/cM/cB | Gọi trong pipeline |
| `KHUNG_TRUYEN_PC_MCU.md` | Đặc tả khung nhị phân MCU phải gửi (TV2 làm firmware theo) | G0–G1 |
| `capture_config.example.json` | Mẫu cấu hình: baud, ADC, đơn vị, sensor ID, gain, trigger, session | Chép thành `capture_config.json`, điền sau G0 |
| `export_params.py` | Xuất **cA/cM/cB** cho 4 phương pháp, r từng lượt, sai lệch r theo tải, `centroids.h` cho firmware, manifest SHA256 | Sau `analyze.py` |
| `select_bstar_mstar.py` | Bảng đối chứng 4 phương pháp P01 + đề xuất **B\*/M\*** theo tiêu chí Hướng dẫn mục 7 + dòng gợi ý cho `protocol_lock.csv` | Cuối G1 |
| `paired_table.py` | Bảng đối chứng cặp B\*/M\* trên cùng sự kiện: theo tải, P1/P2, low/high, khối; suy giảm D; ma trận nhầm có cột FAIL | P01 (thăm dò), P02 (sau `evaluate_p02.py`) |
| `error_cases.py` | Hồ sơ ca lỗi: mọi lượt test sai/FAIL, r, khoảng cách tới centroid, biên, SNR, nghi clipping, nhãn gợi ý, dạng sóng SVG, cột để người kiểm điền nguyên nhân | Sau `export_params.py` |
| `selftest_pipeline.py` | Chạy thử toàn chuỗi bằng dữ liệu giả lập + MCU giả lập | Sau mỗi lần sửa mã |
| `rack_common.py` | Hàm dùng chung | – |

## Quy trình P01 (chạy từ thư mục `02_code/tools`)

```
python selftest_pipeline.py
python capture_pc_mcu.py --list-ports
python capture_pc_mcu.py --config capture_config.json --port COM5 --trials ../../03_raw/P01/trials.csv --signals ../../03_raw/P01/signals --raw ../../03_raw/P01/raw_mcu --metadata ../../03_raw/P01/run_metadata.csv --log ../../06_logs/capture_P01_S01.log

python run_p01_pipeline.py --label "P01 du lieu nhom"
```
Kết quả vào `04_results/P01/` (tham_so, chon_B_M, doi_chung, ca_loi, bieu_do), log vào `06_logs/<ngày>_P01_pipeline.log`.
Chạy từng bước bằng tay (nếu cần):
```
cd ../../03_raw/P01 && python audit_p01.py && python analyze.py trials.csv signals results.csv && python summarize.py results.csv && cd ../../02_code/tools
python export_params.py ../../03_raw/P01/trials.csv ../../03_raw/P01/signals ../../04_results/P01/tham_so --results ../../03_raw/P01/results.csv --version P01_YYYYMMDD
python select_bstar_mstar.py ../../03_raw/P01/summary_by_load.csv ../../04_results/P01/chon_B_M
python paired_table.py ../../03_raw/P01/results.csv peak100 energy5 ../../04_results/P01/doi_chung --metadata ../../03_raw/P01/run_metadata.csv
python error_cases.py ../../04_results/P01/tham_so ../../03_raw/P01/signals ../../04_results/P01/ca_loi --metadata ../../03_raw/P01/run_metadata.csv --svg
python plot_p01.py ../../03_raw/P01/summary_by_load.csv ../../04_results/P01/tham_so ../../04_results/P01/bieu_do
```
Thay `peak100 energy5` bằng B\*/M\* do `select_bstar_mstar.py` đề xuất. Nếu B1/B2 hòa, thêm `--tie-baseline peak100` hoặc `energy100` theo chi phí thực tế (nhóm quyết, ghi lý do).

## Tham số cA/cM/cB là gì

Đề cương mục 4.3: với mỗi phương pháp (B1 peak100, B2 energy100, M1 energy5, M2 energy20), r = ln[(f₁+ε)/(f₂+ε)].
cA, cM, cB là **trung vị r của các lượt cal hợp lệ** (kệ trống, điểm P1) ở vùng A, M, B. Lượt test được gán vùng có |r − cz| nhỏ nhất, hòa thì theo thứ tự A, M, B.
Có 4 bộ (12 số) ở P01; P02 cal lại **một lần** khi kệ trống, không cal theo tải. Không có giá trị mặc định: thiếu cal của một vùng thì công cụ dừng.
`params_cA_cM_cB.csv` ghi kèm số lượt cal hợp lệ, Q1/Q3, min/max. `params_manifest.txt` cảnh báo nếu IQR cal ≥ khoảng cách centroid nhỏ nhất (vùng chồng lấn). Giá trị ví dụ cA = 1,2; cM = 0; cB = −1,2 trong đề cương chỉ để minh họa.
`centroids.h` mang phiên bản + SHA256 của `trials.csv` và `analyze.py`, đáp ứng yêu cầu "centroid đúng phiên bản" khi replay trên MCU.

## B\* / M\*

- B\* chọn trong B1/B2, M\* trong M1/M2, trên P01: (1) accuracy thấp nhất qua ba tải cao hơn; (2) accuracy toàn bộ; (3) hòa thì B theo chi phí thực tế, M chọn cửa sổ ngắn hơn.
- Công cụ chỉ **đề xuất**; thầy duyệt rồi mới ghi `protocol_lock.csv`. Không dùng P02 để chọn lại.
- Bảng cặp báo đủ: B đúng/M đúng, chỉ M đúng, chỉ B đúng, cả hai đúng, cả hai sai, M−B (điểm %), D = Acc(empty) − Acc(tải). Lượt FAIL tính sai cho cả hai.

## Giới hạn

- QC tự động trong `capture_pc_mcu.py` không thay QC thiết bị thủ công ở G1. Δt chỉ là “đo thật” khi firmware gửi timestamp từng mẫu (cờ bit4 hoặc dạng văn bản); timestamp vẫn dùng đồng hồ của MCU, nên vẫn cần kiểm fs bằng tín hiệu chuẩn (lưu ở `03_raw/thiet_bi`).
- Biểu đồ là SVG (chèn thẳng vào Word/PowerPoint 365); không cần cài matplotlib.
- Nhãn gợi ý ca lỗi và ngưỡng SNR/biên chỉ để sắp xếp; nếu đưa vào báo cáo, khóa ngưỡng trước khi xem test.
- Khi nhóm chốt MCU khác STM32 Dual ADC, chỉ cần firmware gửi đúng khung trong `KHUNG_TRUYEN_PC_MCU.md`.

## Bổ sung G1 (29/12/2026): loopback, tiến độ, đối chiếu ngưỡng

| Tệp | Việc |
|---|---|
| `loopback_qc.py` + `nguong_loopback.json` | Loopback 2 kênh: offset, nhiễu nền, gain S2/S1, lệch thời gian, clipping, Δt. Ngưỡng là **đề xuất**, thầy duyệt rồi ghi `nguoi_duyet` trước khi đo |
| `doi_chieu_nguong.py` | `--tien-do` khi đang đo; sau khi đủ 126 lượt: cổng QC → ngưỡng ≥33/36 và giảm ≥15 điểm % → điền `05_report/Mau_bao_cao_thay_P01.docx` |
| `selftest_g1.py` | Chạy thử hai công cụ trên bằng dữ liệu giả lập |

Phiếu in để đo: `00_protocol/Phieu_do_G1_Loopback_P01.docx`. Chạy từ `02_code/tools`:
```
python selftest_g1.py
python loopback_qc.py thu --port COM5 --config capture_config.json --out ../../03_raw/thiet_bi/loopback_YYYYMMDD
python doi_chieu_nguong.py --tien-do
python run_p01_pipeline.py --label "P01 du lieu nhom"
python doi_chieu_nguong.py --loopback ../../03_raw/thiet_bi/loopback_YYYYMMDD/loopback_ket_luan.json
```
Nếu dùng DAQ/dao động ký thay cho MCU: đặt các tệp CSV `t_ms,s1,s2` tên `NEN_01.csv`, `LB_01.csv`… vào một thư mục rồi chạy `python loopback_qc.py kiem THU_MUC --config capture_config.json` (`adc_bits`, `scale_s*`, `offset_s*` phải khớp thiết bị).
Báo cáo chỉ kết luận theo ngưỡng khi mọi mục QC đạt.
