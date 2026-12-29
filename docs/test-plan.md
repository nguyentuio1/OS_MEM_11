# Kế hoạch kiểm thử

## Cơ sở đối chiếu

- [Đặc tả CSV và mô hình](spec.md), mục 4 và các quy tắc ALLOC/FREE.
- Issue [#12](https://github.com/nguyentuio1/OS_MEM_11/issues/12), tài liệu
  tính tay tại PR [#24](https://github.com/nguyentuio1/OS_MEM_11/pull/24):
  [`docs/allocator-trace.md`](https://github.com/nguyentuio1/OS_MEM_11/blob/1ce6c1d469f8d0abfa55a3e45d4f05b66fa4d6c1/docs/allocator-trace.md).
  Với cấu hình `memory_size = 100`
  KB, `min_split = 2` KB và `events_basic.csv`, bước 5 là bước đầu First-Fit /
  Best-Fit khác Worst-Fit. Ở bước 5, P4 được cấp tại `start=10` với First-Fit
  và Best-Fit, tại `start=45` với Worst-Fit; các kết quả thao tác vẫn là `OK`.
- Issue [#13](https://github.com/nguyentuio1/OS_MEM_11/issues/13), bảng chỉ số
  tại PR [#25](https://github.com/nguyentuio1/OS_MEM_11/pull/25):
  [`docs/metrics-oracle.md`](https://github.com/nguyentuio1/OS_MEM_11/blob/5a98fe2344e460883badf97f532eb3504d63f9f5/docs/metrics-oracle.md).
  Sau bước 10, First-Fit và Best-Fit
  có `free_total=25`, `largest_free=15`, `external_frag=0.4000`,
  `hole_count=2`, `internal_frag=0`, `utilization=0.7500`,
  `alloc_fail_count=0`; Worst-Fit có cùng các giá trị trừ
  `largest_free=20`, `external_frag=0.2000`.
- Issue [#14](https://github.com/nguyentuio1/OS_MEM_11/issues/14), mô tả GUI
  đã có trên `dev` tại [gui-wireframe.md](gui-wireframe.md), mục 5: so sánh
  ba chiến lược, ánh xạ kết quả step 4, phân biệt lỗi CSV và lỗi sự kiện, và
  trạng thái giao diện khi hết sự kiện. Kết quả E2E cần xác nhận banner, trace,
  bản đồ không đổi khi lỗi nghiệp vụ, và các giá trị summary cuối.

Mã lõi First-Fit của #33 đã có trên `dev` và nhánh kiểm thử hiện tại; các tài
liệu tính tay của #12 và #13 được dùng làm oracle tham chiếu. Các ca core được
chạy trực tiếp với `src.core.allocator.Allocator`, không phụ thuộc GUI.

## Các ca kiểm thử

| Mã ca | Phân loại (Core / E2E) | Dữ liệu vào | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|---|
| Q3-01 | Core | `input/memory_config.csv` + `input/events_basic.csv`; First-Fit. | **Ca Q3 thông thường.** 10 sự kiện đều trả `OK`. Sau bước 5, P4 tại `start=10`, `block_size=8`; sau bước 10, map có các block `(0,10,FREE)`, `(10,8,P4)`, `(18,12,P5)`, `(30,15,FREE)`, `(45,30,P6)`, `(75,25,P7)`. Chỉ số cuối: `25,15,0.4000,2,0,0.7500,0` theo thứ tự các cột summary từ `free_total` đến `alloc_fail_count`. | Đạt: mã kết quả và bản đồ cả 10 bước khớp bảng tính tay; 4 chỉ số `summarize()` cuối (`free_total`, `largest_free`, `hole_count`, `internal_frag`) khớp. Chưa kiểm tra `external_frag`, `utilization`, `alloc_fail_count`. | Đạt phần lõi tuần 3 |
| Q3-02 | Core | `memory_size=100`, `min_split=2`; trạng thái trước lệnh gồm P1 chiếm `[0,90)` và hố `[90,100)`; chạy `ALLOC P2 8`. | **Ca Q3 biên — dư đúng `min_split`.** Kết quả `OK`; tạo P2 `[90,98)` kích thước 8 KB và hố `[98,100)` kích thước 2 KB. `internal_frag=0`, `free_total=2`, `largest_free=2`, `hole_count=1`, `utilization=0.9800`. | Đạt phần lõi: `OK`; P2 `[90,98)`, hố dư `[98,100)` kích thước 2 KB; metrics `0,2,2,1` (internal_frag, free_total, largest_free, hole_count). Chưa kiểm tra `utilization`. | Đạt phần lõi tuần 3 |
| Q3-03 | Core | `memory_size=80`, `min_split=2`; `ALLOC P1 20`, `ALLOC P2 10`, `ALLOC P3 20`, `ALLOC P4 10`, `ALLOC P5 20`, `FREE P1`, `FREE P3`, `ALLOC P6 15`; chạy cả Best-Fit và Worst-Fit. | **Ca Q3 dễ sai — hai hố bằng nhau.** Trước P6 có hai hố 20 KB tại `start=0` và `start=30`. Cả Best-Fit và Worst-Fit chọn hố bằng nhau có `start` thấp nhất: P6 ở `start=0`, `block_size=15`, hố còn lại `[15,20)` kích thước 5 KB và hố `[30,50)` kích thước 20 KB. |  | Chưa chạy |
| CORE-04 | Core | `memory_size=60`, `min_split=2`; `ALLOC P1 10`, `ALLOC P2 20`, `ALLOC P3 10`, `ALLOC P4 20`, `FREE P1`, `FREE P3`, `FREE P2`. | FREE P2 gộp cả hố trái và phải thành một hố `[0,40)`; map cuối gồm hố 40 KB và P4 `[40,60)`. Tổng block vẫn 60 KB, không còn hai hố liền kề. | `FREE P2` trả `("OK", 0, 40)`; map là hố `[0,40)` và P4 `[40,60)`. | Đạt phần lõi tuần 3 |
| CORE-05 | Core | `memory_size=100`, `min_split=2`; `ALLOC P1 10`, tiếp đó `ALLOC P1 5`. | Lệnh thứ hai ghi `ERR_DUP_PID`; trạng thái block giữ nguyên, dòng trace vẫn có mặt và `alloc_fail_count` không tăng. | Đã xác nhận `ERR_DUP_PID` và bản đồ trước/sau không đổi. Chưa kiểm tra `alloc_fail_count` và chưa đối chiếu dòng trace với thao tác này. | Đạt phần lõi tuần 3 |
| CORE-06 | Core | `memory_size=100`, `min_split=2`; `FREE P404` khi PID chưa được cấp phát. | Kết quả `ERR_UNKNOWN_PID`; trạng thái block giữ nguyên, dòng trace vẫn có mặt và `alloc_fail_count` không tăng. | Đã xác nhận `ERR_UNKNOWN_PID` và bản đồ trước/sau không đổi. Chưa kiểm tra `alloc_fail_count` và chưa đối chiếu dòng trace với thao tác này. | Đạt phần lõi tuần 3 |
| CORE-07 | Core | `memory_size=100`, `min_split=2`; `ALLOC P1 15`, `ALLOC P2 70`, `ALLOC P3 15`, `FREE P1`, `FREE P3`, `ALLOC P4 20`. | Ở lệnh cuối `free_total=30` nhưng `largest_free=15`; kết quả `FAIL_NO_SPACE`, trạng thái block không đổi, `alloc_fail_count=1`. | Đã xác nhận `free_total=30`, `largest_free=15`, `FAIL_NO_SPACE` và bản đồ trước/sau không đổi. Chưa kiểm tra `alloc_fail_count`. | Đạt phần lõi tuần 3 |
| E2E-08 | E2E | Nạp file CSV rỗng làm file sự kiện; lặp lại với file cấu hình rỗng. | Từ chối nạp; hộp lỗi nêu tên file, dòng 1 và lý do; không thay dữ liệu/trạng thái đã nạp trước đó. |  | Chưa chạy |
| E2E-09 | E2E | File sự kiện có header sai hoặc thiếu/thừa cột; một biến thể có `ALLOC` với size trống/âm; một biến thể có `FREE` nhưng size khác trống; một biến thể có `pid=FREE` (ví dụ `1,ALLOC,FREE,8`). | Từ chối toàn bộ file trước khi chạy; báo đúng tên file, dòng lỗi và lý do. Không ghi các dòng này thành lỗi sự kiện trong trace. |  | Chưa chạy |
| E2E-10 | E2E | Chạy `events_basic.csv` đến bước 5, rồi chạy hết và xuất trace + summary. | GUI làm nổi bật block vừa đổi; step 5 hiển thị `OK`, P4 ở `start=10` cho First-Fit / Best-Fit và `start=45` cho Worst-Fit. Sau bước 10, summary và bản đồ khớp oracle #12/#13; trace đúng header 12 cột. |  | Chưa chạy |
| E2E-11 | E2E | Với cấu hình `memory_size=100` KB, `min_split=2` KB, lần lượt chạy `ALLOC P1 10`, `ALLOC P1 5`, `FREE P404`, `ALLOC P2 101`, `FREE P1`. | Trace có 5 dòng theo thứ tự kết quả `OK`, `ERR_DUP_PID`, `ERR_UNKNOWN_PID`, `FAIL_NO_SPACE`, `OK`. Sau cùng, toàn bộ 100 KB là một hố trống và `alloc_fail_count=1`; mô phỏng chạy tiếp sau mỗi lỗi nghiệp vụ. |  | Chưa chạy |

## Lần chạy hiện tại

- Lệnh: `python -m pytest -q`
- Kết quả thực tế: `37 passed in 0.14s`.
- Đã chạy: Q3-01, Q3-02, CORE-04 đến CORE-07; các ca vừa khít, dư 1 KB
  dưới ngưỡng `min_split=2` KB và giải phóng/cấp lại cùng PID; oracle First-Fit
  đọc đủ 10 sự kiện CSV và đối chiếu mã kết quả cùng toàn bộ bản đồ sau từng
  bước.
- Chưa chạy: Q3-03 (tuần 4) và các ca cần GUI (E2E-08 đến E2E-11).

## Kế hoạch Stress Test

1. **Tạo dữ liệu có thể tái lập:** dùng `random.Random(42)` với cấu hình
   `memory_size=100000` KB, `min_split=2` KB. Với mỗi `step` từ 1 đến N, theo
   thứ tự gọi `rng.choice(("ALLOC", "FREE"))`, `rng.randint(1, N // 10)` để
   tạo PID `P<n>`, rồi nếu là `ALLOC` gọi `rng.randint(1, 1000)` để tạo size
   KB (với `FREE`, để size trống). Sinh trước các chuỗi 1.000, 10.000 và
   100.000 sự kiện; dùng cùng chuỗi cho cả First-Fit, Best-Fit và Worst-Fit.
   Ghi seed, phiên bản Python và dữ liệu/cấu hình đã sinh để tái lập đúng chuỗi.
2. **Tách phép đo:** sinh dữ liệu và phân tích cấu hình/CSV trước khi bấm giờ.
   Dùng `time.perf_counter()` ngay trước vòng chạy phần lõi và dừng ngay sau
   sự kiện cuối. Đo riêng theo từng chiến lược; tính thời gian của xử lý
   ALLOC/FREE và cập nhật metrics, không tính sinh dữ liệu, đọc/ghi CSV, tạo
   widget, vẽ/cập nhật GUI hay chờ giao diện.
3. **Lặp và báo cáo:** thực hiện 5 lượt mỗi cỡ dữ liệu / chiến lược từ trạng
   thái bộ nhớ mới; báo cáo median thời gian và thời gian mỗi sự kiện. Không
   gộp thời gian I/O hoặc GUI vào kết quả. Ghi rõ máy, phiên bản Python và
   cấu hình thử nghiệm để so sánh được.
4. **Kiểm tra đúng đắn riêng:** sau mỗi sự kiện xác minh tổng kích thước block
   bằng `memory_size`, block có size dương, liên tục không chồng lấn/không khe
   hở, và không có hai hố kề nhau. Báo riêng kết quả kiểm tra bất biến; không
   tính chi phí kiểm tra này vào số đo thời gian lõi.
