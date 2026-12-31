# Ho so ca loi

Luot test: 108. Phuong phap: peak100, energy100, energy5, energy20.

Nhan goi y tu dong, CHUA phai nguyen nhan. Moi ca can xem dang song, anh ga va nhat ky thu roi dien cot nguyen_nhan_xac_nhan.

## So ca theo phuong phap va tai

| Phuong phap | empty | balanced | asymmetric | Tong |
|---|---|---|---|---|
| peak100 (B1) | 1 | 24 | 0 | 25 |
| energy100 (B2) | 1 | 24 | 24 | 49 |
| energy5 (M1) | 1 | 0 | 0 | 1 |
| energy20 (M2) | 1 | 24 | 24 | 49 |

## Nhan goi y

| Phuong phap | F_THU | F_QC | F_BIEN | F_TAI | F_P2 | F_KHAC |
|---|---|---|---|---|---|---|
| peak100 | 1 | 0 | 0 | 24 | 12 | 0 |
| energy100 | 1 | 0 | 0 | 48 | 24 | 0 |
| energy5 | 1 | 0 | 0 | 0 | 0 | 0 |
| energy20 | 1 | 0 | 0 | 48 | 24 | 0 |

## Cap nham (vung chuan -> du doan)

- energy100: A -> B: 12
- energy100: B -> A: 12
- energy100: B -> FAIL: 1
- energy100: M -> A: 12
- energy100: M -> B: 12
- energy20: A -> B: 12
- energy20: B -> A: 12
- energy20: B -> FAIL: 1
- energy20: M -> A: 12
- energy20: M -> B: 12
- energy5: B -> FAIL: 1
- peak100: B -> FAIL: 1
- peak100: B -> M: 12
- peak100: M -> A: 12

Mot luot co the co nhieu nhan. Khong sua nhan chuan/split sau test; khong xoa ca loi.
