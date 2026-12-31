# Đặc tả khung truyền MCU → PC (RKV1) – bản đề xuất 16/12/2026, cập nhật 29/12/2026

Cập nhật 29/12: mặc định **960 mẫu/kênh** (160 trước trigger + 800 từ t = 0, tức −20 … +99,875 ms, vẫn qua điều kiện của analyze.py: t cuối ≥ 99,8 ms); thêm cờ bit4 kèm **timestamp từng mẫu** để PC đo Δt thật; thêm **dạng văn bản** cho firmware dùng printf.

Áp dụng cho `capture_pc_mcu.py`. Firmware (TV2) chỉ cần tuân thủ đặc tả này; MCU cụ thể chốt sau G0. Có thể đổi khi nhóm chốt thiết bị, nhưng phải tăng số phiên bản và sửa tool cùng lúc.

## Luồng
1. PC gửi `ARM\n` (cấu hình được trong `arm_command`).
2. MCU lấy mẫu liên tục 2 kênh đồng thời (ví dụ STM32 Dual ADC regular simultaneous + DMA vòng), giữ bộ đệm vòng ≥ 20 ms.
3. Khi trigger (ngoài hoặc ngưỡng), MCU chốt chỉ số mẫu trigger, thu thêm ≥ 100 ms, rồi gửi **một** khung. Mốc 0 dùng chung cho hai kênh, không căn đỉnh từng kênh.
4. Trong lúc gửi khung, không ghi đè vùng dữ liệu đang gửi (double buffer).

## Bố cục khung (little-endian)

| Byte | Kiểu | Trường | Ghi chú |
|---|---|---|---|
| 0–3 | char[4] | magic | `RKV1` |
| 4 | uint8 | version | 1 |
| 5 | uint8 | flags | bit0 clip S1, bit1 clip S2, bit2 overrun/mất mẫu, bit3 trigger ngoài, bit4 có timestamp từng mẫu |
| 6–7 | uint16 | seq | đếm khung tăng dần |
| 8–11 | uint32 | fs_hz | tần số lấy mẫu mỗi kênh theo timer (vd 8000) |
| 12–13 | uint16 | n_pre | số mẫu trước trigger (8 kHz: 160) |
| 14–15 | uint16 | n_post | số mẫu từ trigger trở đi, gồm mẫu t = 0 (8 kHz: 800 → tới +99,875 ms; 801 cũng được) |
| 16–19 | uint32 | tick_us | thời điểm trigger theo đồng hồ MCU (µs) |
| 20–23 | uint32 | counter0 | chỉ số mẫu toàn cục của mẫu đầu khung (kiểm mất mẫu giữa phiên) |
| 24 … | int16 × 2 × N | mẫu | N = n_pre + n_post; xen kẽ s1, s2, s1, s2 …; giá trị ADC thô |
| (nếu bit4) | uint32 × N | t_us | thời điểm từng cặp mẫu theo timer µs của MCU (vd TIM2 32 bit chạy 1 MHz, đọc trong ngắt DMA half/full) |
| cuối | uint32 | crc32 | CRC-32 (IEEE, như `zlib.crc32`) trên toàn bộ byte từ magic đến hết mẫu |

Kích thước ở 8 kHz, 960 mẫu: 24 + 960 × 4 + 4 = 3.868 byte (có timestamp: 7.708 byte); ở 921.600 baud khoảng 42 ms (84 ms). USB-CDC của STM32 nhanh hơn nhiều, baud không có ý nghĩa.
Có timestamp: PC tính t_ms = (t_us[i] − t_us[n_pre]) / 1000, tức Δt **đo thật**. Không có: t_ms = (i − n_pre) × 1000 / fs_hz (Δt theo cấu hình, chưa đo; khi đó phải kiểm fs bằng tín hiệu chuẩn ở G1).

## Dạng văn bản (tùy chọn, `--format text`)

```
#RKV1T seq=12 fs=8000 n_pre=160 n_post=800 flags=8
t_us,s1,s2
1000000,2051,2047
1000125,2049,2050
... (đủ 960 dòng)
#END
```
Dòng ngoài khung (log khởi động…) bị bỏ qua. Thiếu dòng → khung hỏng. Dạng này chậm (≈ 15–20 byte/dòng) nên chỉ hợp với USB-CDC. Đổi đơn vị (count → V) bằng `scale_s*`/`offset_s*` trong cấu hình; hai kênh phải cùng đơn vị.

## Mẫu C (tham khảo, chưa chạy trên phần cứng)

```c
#pragma pack(push, 1)
typedef struct {
  char     magic[4];   /* "RKV1" */
  uint8_t  version;    /* 1 */
  uint8_t  flags;
  uint16_t seq;
  uint32_t fs_hz;
  uint16_t n_pre, n_post;
  uint32_t tick_us, counter0;
} rkv1_hdr_t;          /* 24 byte */
#pragma pack(pop)
/* Gửi: hdr, rồi int16_t s[2*N] xen kẽ, rồi uint32_t crc = crc32(hdr + mẫu). */
```

## Kiểm tra tức thì ở PC (in ngay sau mỗi lần gõ)
- Δt: trung vị, min, max, độ lệch so với trung vị; fs đo; số khoảng trống > 1,5 Δt. FAIL nếu fs < 8 kHz, lệch > 10 % (đúng ngưỡng của analyze.py) hoặc có khoảng trống/cờ overrun.
- Clipping từng kênh: số mẫu chạm biên ADC (0 hoặc 4095 với 12 bit) hoặc cờ clip → FAIL; ≥ 3 mẫu liên tiếp bằng đỉnh → cảnh báo (nghi bão hòa AFE); kèm biên dự trữ (%), đỉnh, nhiễu nền.
- Độ dài: t đầu ≤ −19,8 ms, ≥ 20 mẫu trước trigger, t cuối ≥ 99,8 ms.
- Chạy luôn `features()` của analyze.py trên file vừa ghi: báo “chấp nhận” kèm 4 giá trị r, hoặc lý do analyze.py sẽ loại.
Sai CRC/độ dài → khung hỏng → FAIL. File `.bin` gốc luôn được lưu, kể cả khi FAIL. `python capture_pc_mcu.py --decode Txxx.bin` để giải lại.
