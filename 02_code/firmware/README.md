# Firmware STM32F103C8T6 (`MKE-K06` Blue Pill) — RACK V2.0 (`RKV1`)

Firmware lấy mẫu đồng thời 2 kênh `ADC1 (PA0)` + `ADC2 (PA1)` ở đúng `8.000 Hz` bằng phần cứng (`TIM3 TRGO` + `Dual Regular Simultaneous` + `DMA1_Channel1` vòng) và truyền khung nhị phân `RKV1` (`3.872 byte`, `CRC-32`) qua `USART1 (PA9/PA10)` ở tốc độ `921.600 bps`.

## 1. Sơ đồ nối dây chuẩn

### A. Nạp firmware (`Mini ST-Link V2` ↔ hàng 4 chân SWD của `MKE-K06`)
*(KHÔNG cắm cáp USB-C vào `MKE-K06` khi đang nạp qua ST-Link)*
- `3.3V` ↔ `3.3V`
- `GND` ↔ `GND`
- `SWDIO` ↔ `SWDIO`
- `SWCLK` ↔ `SWCLK`

### B. Thu dữ liệu (`CP2102 USB–TTL` ↔ `MKE-K06`)
*(Rút `ST-Link V2` ra trước; cấp nguồn `3.3V` từ `CP2102` hoặc từ USB-C — KHÔNG cấp 2 nguồn cùng lúc)*
- `CP2102 GND` ↔ `MKE-K06 GND`
- `CP2102 TXD` ↔ `MKE-K06 A10` (`PA10` = `USART1_RX`)
- `CP2102 RXD` ↔ `MKE-K06 A9` (`PA9` = `USART1_TX`)
- `CP2102 3V3` ↔ `MKE-K06 3V3` *(nếu không cắm cáp USB-C)*

### C. Kiểm tra Loopback QC (chưa cần cảm biến Piezo)
- Nối `PB6` (`TIM4_CH1`, xung vuông `200 Hz`) qua cầu chia áp (ví dụ `10 kΩ` nối tiếp `10 kΩ` xuống `GND`, hoặc qua 2 kênh AFE) vào chung `PA0` và `PA1`.

## 2. Các bước thủ công để tự biên dịch và nạp lại firmware

Mở PowerShell tại thư mục `02_code/firmware`:

```powershell
# 1. Chỉ biên dịch (kiểm tra lỗi code)
python -m platformio run

# 2. Biên dịch và nạp thẳng lên MKE-K06 qua ST-Link V2
python -m platformio run -t upload
```

## 3. Lệnh điều khiển qua Serial (`921600 bps`, kết thúc bằng `\n`)
- `PING\n` → trả về `PONG RKV1\n` (kiểm tra kết nối UART).
- `ARM\n` → vào chế độ chờ va chạm (đèn `PC13` sáng liên tục); khi `|s1 - nền| > ngưỡng` hoặc `|s2 - nền| > ngưỡng`, thu đủ `-20..+100 ms` (`961` mẫu/kênh) rồi gửi đúng 1 khung `RKV1`.
- `TRIG\n` → chụp ngay 1 khung `961` mẫu/kênh (dùng để kiểm tra nhiễu nền và Loopback QC).
- `PWM1\n` / `PWM0\n` → bật / tắt xung vuông `200 Hz` trên chân `PB6`.
- `THR <số>\n` → đổi ngưỡng kích hoạt (mặc định `120` count ≈ `97 mV`, hợp lệ `10..1500`).
