# Đặc tả khung truyền MCU → PC (RKV1) – bản đề xuất 16/12/2026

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
| 5 | uint8 | flags | bit0 clip S1, bit1 clip S2, bit2 overrun/mất mẫu, bit3 trigger ngoài |
| 6–7 | uint16 | seq | đếm khung tăng dần |
| 8–11 | uint32 | fs_hz | tần số lấy mẫu mỗi kênh theo timer (vd 8000) |
| 12–13 | uint16 | n_pre | số mẫu trước trigger (8 kHz: 160) |
| 14–15 | uint16 | n_post | số mẫu từ trigger trở đi, gồm mẫu t = 0 (8 kHz: 801 → tới +100 ms) |
| 16–19 | uint32 | tick_us | thời điểm trigger theo đồng hồ MCU (µs) |
| 20–23 | uint32 | counter0 | chỉ số mẫu toàn cục của mẫu đầu khung (kiểm mất mẫu giữa phiên) |
| 24 … | int16 × 2 × N | mẫu | N = n_pre + n_post; xen kẽ s1, s2, s1, s2 …; giá trị ADC thô |
| cuối | uint32 | crc32 | CRC-32 (IEEE, như `zlib.crc32`) trên toàn bộ byte từ magic đến hết mẫu |

Kích thước ở 8 kHz: 24 + 961 × 4 + 4 = 3.872 byte; ở 921.600 baud mất khoảng 42 ms.
PC tính t_ms = (i − n_pre) × 1000 / fs_hz, nên t chạy từ −20 đến +100 ms. Đổi đơn vị (count → V) bằng `scale_s*`/`offset_s*` trong cấu hình; hai kênh phải cùng đơn vị.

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

## Kiểm tra ở PC
Sai CRC/độ dài → khung hỏng; cờ clip hoặc mẫu chạm biên ADC → FAIL clipping; cờ overrun → FAIL mất mẫu; fs < 8000, pre < 20 ms, post < 100 ms → FAIL. File `.bin` gốc luôn được lưu, kể cả khi FAIL. `python capture_pc_mcu.py --decode Txxx.bin` để giải lại.
