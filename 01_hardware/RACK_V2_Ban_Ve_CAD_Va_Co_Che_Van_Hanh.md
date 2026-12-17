# Hồ Sơ Bản Vẽ Phác Thảo Kỹ Thuật (CAD) & Cơ Chế Vận Hành — RACK V2.0

> [!WARNING]
> Toàn bộ 3 bản vẽ dưới đây là **bản vẽ phác thảo kỹ thuật dự thảo cho Cổng G0** (*không phải bản vẽ kết cấu chịu lực hay thiết bị đã chế tạo*). Kích thước thực tế của kệ, tọa độ 6 điểm `P1/P2` và khối lượng tải sẽ được đo kiểm, chụp ảnh kèm thước và khóa chính thức sau khi giảng viên duyệt `G0`.

---

## Bản Vẽ 01/03 — Tổng Thể Mô Hình Kệ Kim Loại 2 Khoang (3 Hình Chiếu ISO-E & Mặt Cắt Gá Cảm Biến)

![Bản vẽ 01/03 — Tổng thể mô hình kệ 3 hình chiếu và chi tiết mặt cắt gá cảm biến Piezo S1/S2](CAD_Sheet1_MoHinhKe_3HinhChieu.png)

### Thuyết minh kết cấu & dung sai lắp dựng
* **Khung kệ đề xuất:** Thép V lỗ `V30×30×1.8 mm` (hoặc `V30×50`), kết cấu **2 khoang – 3 cặp trụ đứng** (`L = 1000 mm`, `H = 750 mm`, `D = 350 mm`), liên kết bulông `M6/M8` kèm **ke góc chữ L** tại mọi nút giao và **thanh giằng chéo hai mặt bên** để loại bỏ dao động lắc lỏng.
* **Đế chân cố định:** Lót đệm cao su phẳng chống trượt; kiểm tra độ thăng bằng trước mọi phiên đo (dừng ngay nếu kệ rung lỏng hoặc nghiêng).
* **Hệ tọa độ chuẩn (khóa tại G0):**
  * Trục `X`: dọc chiều dài kệ từ trụ trái (`X = 0`) sang trụ phải (`X = 1000 mm`).
  * Trục `Y`: vuông góc mặt chính diện kệ, hướng từ trước ra sau (**phương lực kích thích `+Y` trùng trục nhạy của cảm biến `S1`, `S2`**).
  * Trục `Z`: phương thẳng đứng từ mặt sàn/bàn (`Z = 0`) lên đỉnh kệ (`Z = 750 mm`).
* **6 điểm kích thích cố định trên thanh dầm trước (`Z = 250 mm`):**
  * **Vùng `A` (`0..333 mm`):** `A-P1` (`X = 80 mm` — `cal` + `test`), `A-P2` (`X = 220 mm` — chỉ `test`).
  * **Vùng `M` (`333..667 mm`):** `M-P1` (`X = 430 mm` — `cal` + `test`), `M-P2` (`X = 570 mm` — chỉ `test`).
  * **Vùng `B` (`667..1000 mm`):** `B-P1` (`X = 780 mm` — `cal` + `test`), `B-P2` (`X = 920 mm` — chỉ `test`).
* **Yêu cầu gá cảm biến Piezo `S1/S2` (Chi tiết A):**
  * Gắn đối xứng tại mặt trước trụ trái (`X = 0, Z = 315 mm`) và trụ phải (`X = 1000 mm, Z = 315 mm`).
  * **Bắt buộc dùng lớp liên kết cứng và mỏng** (keo Epoxy 2 thành phần hoặc băng keo 2 mặt siêu mỏng không xốp) — **tuyệt đối không dùng băng keo xốp dày** vì sẽ làm suy hao sóng tần số cao ở cửa sổ sớm `5 ms / 20 ms`.
  * Hai dây tín hiệu `S1`, `S2` phải dùng **cáp bọc nhiễu cùng chiều dài**, có **kẹp giữ dây chống kéo (strain relief)** ngay sát cảm biến để tránh nhiễu rung dây (triboelectric noise).

---

## Bản Vẽ 02/03 — Cơ Chế Kích Thích 2 Mức Lặp Lại & 3 Cấu Hình Tải Trọng

![Bản vẽ 02/03 — Cơ chế con lắc kích thích 2 mức và 3 cấu hình tải trọng](CAD_Sheet2_CoCauKichThich_TaiTrong.png)

### Thuyết minh cơ cấu kích thích (Con lắc nhẹ 2 mức)
* **Mục đích:** Tạo ra 2 mức năng lượng kích thích nhẹ `low` và `high` **lặp lại ổn định qua 126–234 lượt** mà không cần mua búa đo lực đắt tiền, không làm móp/hỏng kệ.
* **Cấu tạo:** Giá đỡ di động đặt sát từng điểm `P1/P2`, có **cữ canh khoảng cách $d_0$** giữ đầu bi thép ($m \approx 50\text{–}100\text{ g}$, bọc 1 lớp đệm cao su/băng keo mỏng tránh clipping) chạm nhẹ vuông góc mặt dầm đúng tại vị trí thẳng đứng $\theta = 0^\circ$.
* **Định chuẩn 2 mức góc thả trên thước cung:**
  $$E = m g L_p (1 - \cos\theta)$$
  * Mức **`low`** ($\theta_1 = 25^\circ$, $L_p = 250\text{ mm}$): $1 - \cos 25^\circ \approx 0.0937$.
  * Mức **`high`** ($\theta_2 = 45^\circ$, $L_p = 250\text{ mm}$): $1 - \cos 45^\circ \approx 0.2929 \Rightarrow \frac{E_{\text{high}}}{E_{\text{low}}} \approx 3.13$.
  * *(Lưu ý tuân thủ đề cương: chỉ gọi là 2 mức kích thích tương đối `low`/`high`, không gọi là lực đã đo bằng Newton).*
* **Quy trình chống va chạm kép (Anti-double-hit):**
  1. Kéo cánh tay lắc chạm chốt hãm ($\theta_1$ hoặc $\theta_2$), thả tự do hoàn toàn (không đẩy tay).
  2. Ngay khi đầu bi chạm dầm lần 1 và bật nảy ra, người thao tác đỡ giữ lại ngay để **tuyệt đối không có cú chạm thứ 2 trong khung `[0, 100) ms`**.

### Thuyết minh 3 cấu hình tải & cơ chế tháo/lắp độc lập
* **An toàn cơ học:** Mọi khối tải đặt trên tầng `Z = 600 mm` (can/chai nước đóng nắp cân chính xác hoặc tạ/sách đóng khối) đều nằm trong **thanh gờ chắn trượt** và **ràng dây cố định**; chỉ thao tác khi đủ 2 người.
* **So sánh 3 trạng thái tải:**
  * `empty` (`0 kg`): Hiệu chỉnh duy nhất 1 lần (`cal`, 18 lượt tại `P1`) để tính 3 trung vị $c_A, c_M, c_B$.
  * `balanced` (đều 4 ô `L1–L4`, vd: $4 \times 2\text{ kg}$): Khối lượng tăng đối xứng, hạ tần số riêng $\omega \propto \sqrt{k/m}$ và tăng cản.
  * `asymmetric` (dồn tải lệch 1 khoang `L1–L2`, vd: $2 \times 4\text{ kg}$): Tạo bất đối xứng khối lượng mạnh nhất → kiểm chứng rõ nhất sự suy giảm của cửa sổ dài `100 ms` và khả năng chống lệch của cửa sổ sớm `5/20 ms`.

---

## Bản Vẽ 03/03 — Sơ Đồ Mạch AFE 2 Kênh, STM32 Dual ADC & Cơ Chế Vận Hành Thời Gian Thực

![Bản vẽ 03/03 — Sơ đồ mạch AFE 2 kênh đồng nhất, STM32 Dual ADC và cơ chế vận hành](CAD_Sheet3_HeThongDienTu_VanHanh.png)

### Thuyết minh mạch điều hòa tín hiệu (AFE) & thông số tính toán
1. **Tầng cảm biến & xả tĩnh điện:** Piezo song song điện trở $R_p = 1\text{ M}\Omega$ để định thiên áp DC đầu vào về $V_{\text{ref}}$ và xả điện tích tĩnh.
2. **Tầng bảo vệ quá áp bắt buộc:** Điện trở hạn dòng $R_{\text{in}} = 10\text{ k}\Omega$ + cặp diode kẹp Schottky `BAT54S` (hoặc `1N4148`) nối lên `3.3V` và `GND` → kẹp mọi xung áp cao từ Piezo trong dải an toàn `0…3.3 V` trước khi vào Op-Amp/ADC.
3. **Tầng nâng áp nền & đệm cân bằng:** Op-Amp đôi rail-to-rail `MCP6002` (chạy đơn nguồn `3.3V`, chung 1 IC cho cả 2 kênh để giảm sai lệch nhiệt) nâng điểm tĩnh lên $V_{\text{ref}} = 1.65\text{ V}$ (tạo bởi cầu chia áp đối xứng kèm tụ lọc $10\text{ }\mu\text{F}$ dùng chung cho 2 kênh).
4. **Tầng lọc thông thấp chống Aliasing (Anti-Aliasing):**
   $$f_c = \frac{1}{2\pi R_f C_f} = \frac{1}{2\pi \cdot 4.7\text{ k}\Omega \cdot 10\text{ nF}} \approx 3.39\text{ kHz} < \frac{f_s}{2} = 4.0\text{ kHz}$$
5. **Lấy mẫu đồng thời phần cứng trên STM32 (`F103C8T6` hoặc `F407VET6`):**
   * `TIM3` tạo xung trigger phần cứng đúng `8.000 Hz` ($\Delta t = 0.125\text{ ms}$).
   * `ADC1 (PA0)` và `ADC2 (PA1)` chạy chế độ **Dual Regular Simultaneous Mode** → chốt mẫu 2 kênh **cùng một chu kỳ xung clock** ($\Delta t_{\text{sync}} = 0\text{ ns}$).
   * `DMA1` ghi trực tiếp sang **Double Ring Buffer** (`960 mẫu × 2 kênh × 2 byte = 3.840 byte` mỗi khung; double buffer = `7.680 byte` RAM).
6. **Cơ chế Tự kiểm chuẩn Loopback QC (thay thế Oscilloscope ở G0–G1):**
   * Cắm jumper nối chân `TIM2_PWM` (qua cầu chia áp nhỏ ~0.5 Vpp) vào **chung đầu vào 2 kênh AFE**.
   * Thu dữ liệu về Python để chứng minh trực quan: **độ lệch pha = 0 mẫu**, **sai lệch gain 2 kênh** (hệ số hiệu chỉnh nếu có), **mức nhiễu nền khi tĩnh**, và **không rớt mẫu**.

### Chu trình vận hành theo 2 chế độ làm việc

| Bước | Chế độ `P01 / P02` (Thu dữ liệu & đối chứng trên PC) | Chế độ `E03` (Nguyên mẫu MCU chạy độc lập) |
| :--- | :--- | :--- |
| **1. Chờ sự kiện** | `DMA` ghi vòng liên tục đoạn pre-trigger `20 ms` (`160 mẫu/kênh`). Tool PC hiển thị mã lượt cần gõ (vd: `T019 — empty — B — P1 — high`). | `DMA` ghi vòng liên tục đoạn pre-trigger `20 ms`; màn hình OLED ở trạng thái `READY` (không ghi *"kệ an toàn"*). |
| **2. Trigger chung** | Phát hiện vượt ngưỡng đầu tiên trên kênh 1 **hoặc** kênh 2 (`|s1 − a0| > Vth` hoặc `|s2 − b0| > Vth`) → khóa **1 mốc `t = 0 ms` chung cho cả hai kênh**. | Tương tự; ghi lại timestamp thời điểm trigger (`trigger_time_s`). |
| **3. Thu đủ khung & QC** | Thu nốt `800 mẫu` (`+100 ms`). Kiểm tra tự động: chạm biên `0` hoặc `4095` (clipping), thiếu mẫu, lệch $\Delta t$. | Tương tự (`100 ms` chờ thu đủ cửa sổ dài hoặc rút ngắn theo cửa sổ đã khóa ở `G2`). |
| **4. Xử lý & đầu ra** | Gửi nguyên 960 dòng `(t_ms, s1, s2)` về PC qua USB/UART (~40 ms) → lưu `Txxx.csv` + log gốc; đánh dấu `OK`/`FAIL` + lý do ngay tại chỗ. | Trừ offset → tính đặc trưng $r$ (`< 2 ms`) → chọn vùng $z = \arg\min_z |r - c_z|$ (hoặc từ chối nếu lỗi QC) → hiển thị OLED/LED (`~15 ms`) + ghi log microSD. |
| **5. Khóa chống kích đúp** | Chờ kệ tắt rung hoàn toàn (~2–3 giây) và xác nhận người vận hành trước khi sang lượt kế tiếp. | Giữ thời gian trễ khóa (hold-off ~500 ms) tránh 1 cú va chạm ghi thành 2 sự kiện. Tổng độ trễ: **~115–130 ms $\le$ 200 ms**. |

---

## Bản Vẽ 04/04 — Sơ Đồ Đấu Nối Chi Tiết Từng Chân AFE (MCP6002) & STM32F103C8T6

![Bản vẽ 04/04 — Sơ đồ đấu chân chi tiết AFE và STM32F103C8T6](CAD_Sheet4_SoDoChan_AFE_STM32F103.png)
