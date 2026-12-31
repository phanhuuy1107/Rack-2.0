# P01 - Bang doi chung va de xuat B*/M*

Nguon: <thu_muc_tam>\P01\summary_by_load.csv

| Ma | Phuong phap | empty | balanced | asymmetric | Thap nhat | Toan bo | D bal (pp) | D asym (pp) |
|---|---|---|---|---|---|---|---|---|
| B1 | peak100 | 35/36 (97.22%) | 12/36 (33.33%) | 36/36 (100.0%) | 33.33% (balanced) | 83/108 (76.85%) | 63.89 | -2.78 |
| B2 | energy100 | 35/36 (97.22%) | 12/36 (33.33%) | 12/36 (33.33%) | 33.33% (balanced) | 59/108 (54.63%) | 63.89 | 63.89 |
| M1 | energy5 | 35/36 (97.22%) | 36/36 (100.0%) | 36/36 (100.0%) | 97.22% (empty) | 107/108 (99.07%) | -2.78 | -2.78 |
| M2 | energy20 | 35/36 (97.22%) | 12/36 (33.33%) | 12/36 (33.33%) | 33.33% (balanced) | 59/108 (54.63%) | 63.89 | 63.89 |

Accuracy tinh tren so luot du kien; luot FAIL/khong hop le tinh la sai.

## De xuat B*/M* (can thay duyet)

- B* = peak100 (B1): thang theo tieu chi 1/2
- M* = energy5 (M1): thang theo tieu chi 1/2

## Quy tac sang loc P01 (De cuong 3.2)
- B* peak100 giam 63.89 diem % o mot tai (>=15): neu QC dat, kiem tra nguyen nhan, cua so 5/20 ms va ca sai; trinh de xuat P02.
- M* tot hon B* o tai kem nhat trong pilot: chi la tin hieu tham do, chua chung minh tinh moi.
- QC khong dat thi khong dien giai thuat toan (cong cu nay KHONG kiem tra QC).

## Dong goi y cho protocol_lock.csv

```
field,value,evidence,approved_by,date
baseline_B_star,peak100,04_results/p01_chon_BM/p01_doi_chung_4_phuong_phap.csv,,
candidate_M_star,energy5,04_results/p01_chon_BM/p01_doi_chung_4_phuong_phap.csv,,
windows_ms,100 (B*) / 5 (M*),,,
```
