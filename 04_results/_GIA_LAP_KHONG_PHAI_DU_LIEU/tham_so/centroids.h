/* Tham so phan vung RACK V2 - sinh tu export_params.py. KHONG sua tay. */
#ifndef RACK_CENTROIDS_H
#define RACK_CENTROIDS_H
#define RACK_PARAM_VERSION "P01_20270101"
#define RACK_PARAM_CREATED "2027-01-01T04:55:11"
#define RACK_TRIALS_SHA256 "af41862574faae69d73a40c96b103462f73fef3a2db27b312176b0366dc36b5f"
#define RACK_ANALYZE_SHA256 "8d826911f969b7606832035ec7c6f35775b6edb02a2d8bec056a9d22fdd758fa"
#define RACK_EPS 1e-12f
/* thu tu mang: A, M, B; hoa -> chon A truoc M truoc B */
static const float RACK_C_PEAK100[3] = { 0.49206597f, 0.00271935552f, -0.500022612f }; /* B1, 100 ms */
static const float RACK_C_ENERGY100[3] = { 0.0812815953f, 0.000302803069f, -0.0814507088f }; /* B2, 100 ms */
static const float RACK_C_ENERGY5[3] = { 0.789287303f, 0.000833791902f, -0.798322959f }; /* M1, 5 ms */
static const float RACK_C_ENERGY20[3] = { 0.138856709f, 0.000600242297f, -0.140784452f }; /* M2, 20 ms */
#endif
