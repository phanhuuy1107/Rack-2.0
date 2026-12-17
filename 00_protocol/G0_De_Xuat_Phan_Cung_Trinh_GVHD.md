# Chuẩn Bị Gặp Trực Tiếp Giảng Viên Hướng Dẫn — Chủ Nhật 13/12/2026 (Cổng G0)

* **Người trình bày:** TV2 – Phan Hữu Ý *(cùng phương án nhóm 2 người với TV1 – Huỳnh Thanh Vũ)*
* **Mục tiêu buổi gặp:** Xin thầy duyệt **phương án phần cứng, mô hình kệ, dự toán BOM và nguyên tắc an toàn G0** trước khi chi tiền mua linh kiện và tiến hành lắp đặt `G1`.

---

## 1. Báo cáo hiện trạng thành thật & Đề xuất giải pháp

1. **Tài liệu & mã nguồn (TV1 đã hoàn thành + TV2 đã rà soát chéo):**
   * Đã tổng hợp ma trận **17 tài liệu** (`literature.csv`), viết **1 trang kết luận khoảng trống**, và kiểm tra chạy lại toàn bộ mã nguồn mẫu (`analyze.py --self-test`, `check_published.py`, `evaluate_p02.py --self-test`).
2. **Hiện trạng phần cứng:**
   * Hiện tại khoa/phòng lab không có sẵn kệ kim loại, cảm biến rung hay DAQ 2 kênh, và cá nhân nhóm cũng chưa có sẵn dụng cụ/linh kiện. Nhóm **chưa mua bất kỳ linh kiện nào** theo đúng quy tắc G0 để xin ý kiến thầy trước.
3. **Phương án kỹ thuật đề xuất (`equipment.csv` & `CAD_Sheet4`):**
   * **Bộ thu 2 kênh $\ge 8\text{ kHz}$ + MCU thống nhất:** Dùng **1 bo `STM32F103C8T6` (Blue Pill)** chạy **Dual Regular Simultaneous ADC** (`ADC1` trên `PA0`, `ADC2` trên `PA1`, `TIM3 = 8.000 Hz`, `DMA1` double buffer `7.680 byte < 20 KB RAM`).
     * *Lý do:* Đồng bộ 2 kênh phần cứng (lệch pha `0 ns`), tiết kiệm hàng triệu đồng mua DAQ rời, và dùng **cùng một phần cứng** xuyên suốt từ `P01 → P02 → E03`.
   * **2 cảm biến + Mạch AFE bảo vệ:** **2 đĩa Piezo Ø27/35 mm** + **IC Op-Amp đôi `MCP6002`** (rail-to-rail `3.3 V`, chung nguồn chuẩn `Vref = 1.65 V`), kẹp quá áp bằng `1N4148`, lọc thông thấp `RC` ($f_c \approx 3.39\text{ kHz} < 4\text{ kHz}$), và có **đường Loopback PWM (`PB6`)** tự kiểm chuẩn đồng bộ khi chưa có oscilloscope.

---

## 2. Dự toán ngân sách trình thầy quyết (`BOM.csv`)

| Nhóm hạng mục | Trạng thái | Ước tính (VNĐ) | Ghi chú |
| :--- | :--- | --: | :--- |
| **Điện tử + Cơ khí G1** (`STM32F103`, `ST-Link V2`, `CP2102`, Piezo, `MCP6002`, cáp bọc nhiễu, keo Epoxy, con lắc) | Xin duyệt mua sau G0 | **~444.000 đ** | Nằm gọn trong trần **700.000 đ** của đề cương |
| **Mô hình kệ thép V lỗ 2 khoang** (`1000 × 750 × 350 mm`) | Hỏi thầy xem trường có cho mượn khung nào không, hoặc xin duyệt tự mua bộ mini | **0 đ** *(mượn)* hoặc **~350.000 đ** *(mua)* | Nếu phải tự mua kệ, tổng G1 thành **~794.000 đ** (nhóm tự bù phần kệ hoặc xin điều chỉnh trần dự toán) |
| **G2 / E03** (`OLED`, `LED`, `microSD`, hộp nhựa) | **Hoãn**, chỉ mua nếu qua `G1/G2` | **~125.000 đ** | Chưa chi ở G0/G1 |
| **Dụng cụ đo & tải thử** (`VOM`, mỏ hàn, thước, cân, chai nước làm tải) | Ưu tiên hỏi mượn lab / bạn bè | **0 đ** *(mượn)* | Kiểm áp `3.3 V` và `1.65 V` bằng VOM trước khi cắm ADC |

---

## 3. Ba câu hỏi ngắn cần xin ý kiến trực tiếp của thầy hôm Chủ nhật

1. **Xin duyệt phương án phần cứng `STM32F103C8T6` Dual ADC + 2 Piezo (`MCP6002` AFE):** Thầy xem phương án này có đạt yêu cầu kỹ thuật của G0–G1 không, và trong lab/bộ môn có thể cho nhóm **mượn tạm kệ sắt, đồng hồ VOM, mỏ hàn hay mạch nạp `ST-Link V2`** không ạ?
2. **Xin chốt hướng xử lý chi phí mô hình kệ:** Nếu trường không có kệ để mượn và nhóm tự mua bộ thép V lỗ mini (~350k), tổng dự toán cả G1+G2 có thể vượt nhẹ 700k (~919k nếu tính cả G2) — thầy duyệt giúp nhóm phương án **giữ phần điện tử trong trần 700k và nhóm tự lo phần kệ**, hay điều chỉnh con số trần trong `01_De_cuong_RACK_V2.docx` ạ?
3. **Xin xác nhận hạn nộp chính thức của Hội nghị SV NCKH UTH & các điểm sửa nhẹ đề cương:** Thầy cho nhóm xin mốc hạn nộp của trường và duyệt 6 điểm cập nhật bảng tổng quan (do TV1 đề xuất ở `gop_y_TV2.md`) để nhóm đóng gói hoàn chỉnh `RACK_G0` ạ.

---

## 4. Cam kết an toàn khu vực đo (nộp kèm G0)

* **Kích thích nhẹ, không gây hư hỏng:** Chỉ dùng con lắc nhẹ (`~50–100 g`, đầu bọc đệm mỏng, góc thả `25° / 45°`); tuyệt đối không dùng xe nâng hay lực mạnh.
* **Cố định tải chống rơi (`loads.csv`):** Mọi khối tải trên tầng `Z = 600 mm` (`balanced` / `asymmetric`, dự kiến `8.0 kg`) đều đặt trong gờ chắn và ràng dây cố định; đế chân kệ lót cao su chống trượt.
* **Nguyên tắc 2 người:** Tuyệt đối **không đo thử một mình** khi kệ đang mang tải; dừng ngay lập tức nếu kệ rung lỏng, nghiêng hoặc có hiện tượng rò điện/bất thường.
