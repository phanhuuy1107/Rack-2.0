# RACK 2.0 — Hệ Thống Nhúng Phân Vùng Va Chạm Trên Kệ Hàng Logistics Trong Điều Kiện Tải Trọng Thay Đổi

> *Embedded Impact Zone Localization for Logistics Storage Racks under Varying Loading Conditions*  
> Hội nghị Sinh viên Nghiên cứu Khoa học — Trường ĐH Giao thông Vận tải TP.HCM (UTH), năm học 2026–2027.

## Thành viên thực hiện

| Vai trò | Họ và tên | Mảng phụ trách chính |
| :--- | :--- | :--- |
| **Nhóm trưởng (TV2)** | **Phan Hữu Ý** | Phần cứng, Mạch AFE–STM32F103C8T6, Mô hình kệ, Cơ khí & Tích hợp |
| **Thành viên (TV1)** | **Huỳnh Thanh Vũ** | Xử lý tín hiệu, Python, Tổng quan tài liệu, Khóa giao thức & Phân tích |

## Cấu trúc thư mục (chuẩn `RACK_RETURN/` theo Hướng dẫn V2.0)

```text
Rack-2.0/
├── 00_protocol/     # Đề cương & Hướng dẫn V2.0, phân công, literature.csv, khoảng trống, BOM.csv, protocol_lock.csv
├── 01_hardware/     # equipment.csv, loads.csv, 4 bản vẽ phác thảo CAD (kệ, con lắc, AFE-STM32F103)
├── 02_code/         # Mã nguồn gốc từ gói RACK V2 (P01/, evaluate_p02.py, SHA256SUMS.txt) & firmware/tool sau G0
├── 03_raw/          # Dữ liệu gốc và lịch khóa (P01/, P02/, E03/) — tuyệt đối không sửa lịch hay xóa lượt FAIL
├── 04_results/      # Kết quả phân tích (CSV, biểu đồ, phân tích ca lỗi)
├── 05_report/       # Báo cáo toàn văn, slide bảo vệ, video demo, hướng dẫn sử dụng
└── 06_logs/         # Nhật ký chạy thử độc lập (TV1, TV2) và phiếu rà soát chéo (gop_y_TV2.md)
```

## Trạng thái hiện tại — Cổng G0

- [x] Hoàn thiện ma trận 17 tài liệu (`00_protocol/literature.csv`) & 1 trang khoảng trống (`00_protocol/Ket_luan_khoang_trong_RACK_V2_G0.md`)
- [x] Chạy kiểm tra độc lập mã nguồn mẫu trên cả 2 máy TV1 & TV2 (`06_logs/`)
- [x] Rà soát chéo TV2 → TV1 (`06_logs/gop_y_TV2.md`)
- [x] Lập dự thảo phần cứng G0 (`01_hardware/equipment.csv`, `loads.csv`, `00_protocol/BOM.csv`, 4 bản vẽ CAD)
- [ ] **Chờ duyệt G0 từ Giảng viên hướng dẫn** *(tuyệt đối chưa mua linh kiện trước khi được duyệt)*

## Quy tắc làm việc chung trên Git

1. **Không sửa trực tiếp file của người phụ trách chính mà chưa trao đổi/PR** (giữ lịch sử rà soát chéo).
2. **Không sửa lịch `03_raw/P01/trials_original.csv` và `trials.csv` (trừ cột `status`/`note` khi đo thật)**; không xóa lượt `FAIL`.
3. **Không đưa kết quả `--self-test` hay `published_reanalysis.csv` làm dữ liệu thực nghiệm của nhóm.**
