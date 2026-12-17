# 04_results/ca_loi – Cách lập hồ sơ ca lỗi (RACK V2)

Sinh bằng `02_code/tools/error_cases.py` sau khi có dữ liệu thật. Hiện **chưa có ca lỗi nào** vì chưa thu P01.

Mỗi dòng trong `ca_loi.csv` = một lượt test × một phương pháp mà dự đoán sai hoặc FAIL. Không xóa dòng, không sửa nhãn/split sau test.

## Nhãn gợi ý tự động (chưa phải kết luận)

| Nhãn | Ý nghĩa | Cần kiểm |
|---|---|---|
| F_THU | Lượt không hợp lệ: FAIL khi thu, thiếu file, không đủ −20…100 ms hoặc < 8 kHz | Nhật ký thu, `run_metadata.csv`, file `.bin` |
| F_QC | Nghi clipping (đỉnh phẳng) hoặc SNR thấp so với nền trước trigger | Dạng sóng, gain, gá cảm biến |
| F_BIEN | r sát biên hai vùng (margin nhỏ) | Độ tách centroid; vùng M thường dễ nhầm |
| F_TAI | Tải khác `empty` và trung vị r của (tải, vùng) đã trôi sang vùng dự đoán | `feature_shift.csv`; đây là hiệu ứng đề tài muốn đo |
| F_P2 | Điểm P2, không có trong cal | So P1/P2 cùng tải trong `paired_table` |
| F_KHAC | Không khớp nhãn nào | Xem kỹ dạng sóng, ảnh, ghi chú |

## Người kiểm điền tay
`nguyen_nhan_xac_nhan` (ví dụ: gá S2 lỏng, gõ lệch điểm, tải dịch, clipping S1, nhiễu nền, bản chất vật lý do tải), `nguoi_kiem`, `ngay_kiem`, `ghi_chu`. TV1 lập, TV2 kiểm chéo phần cứng.

## Đưa vào báo cáo
Bảng số ca theo tải và phương pháp, cặp nhầm A↔M↔B, 3–5 ca điển hình kèm dạng sóng (`dang_song/Txxx.svg`), ảnh gá, r và cA/cM/cB. Nêu rõ ca nào do lỗi đo (không diễn giải thuật toán) và ca nào do tải.
