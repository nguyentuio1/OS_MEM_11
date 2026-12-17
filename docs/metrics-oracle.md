# Bảng kết quả mẫu đối chiếu các chỉ số (Metrics Oracle)

Tài liệu này lập bảng kết quả tính tay chuẩn cho 7 chỉ số đánh giá trong [docs/spec.md](spec.md), dựa trên bộ dữ liệu mẫu:
- Cấu hình (`input/memory_config.csv`): `memory_size = 100` KB, `min_split = 2` KB.
- Chuỗi sự kiện (`input/events_basic.csv`): 10 bước từ `step = 1` đến `step = 10`.

---

## 1. Quy ước đơn vị, làm tròn và bản chất chỉ số

### 1.1. Đơn vị và quy tắc làm tròn

| Chỉ số | Tên cột CSV | Đơn vị | Lưu trữ / Xuất CSV | Hiển thị trên GUI |
|--------|-------------|--------|--------------------|-------------------|
| Tổng dung lượng trống (Free total) | `free_total` | KB | Số nguyên (`int`) | Số nguyên + `KB` (vd: `25 KB`) |
| Khối trống lớn nhất (Largest free block) | `largest_free` | KB | Số nguyên (`int`) | Số nguyên + `KB` (vd: `15 KB`) |
| Phân mảnh ngoại (External fragmentation) | `external_frag` | Tỷ lệ `[0, 1)` | Số thực làm tròn 4 chữ số thập phân (vd: `0.4000`) | Phần trăm làm tròn 2 chữ số thập phân (vd: `40.00%`) |
| Số hố (Hole count) | `hole_count` | Hố | Số nguyên (`int`) | Số nguyên (vd: `2`) |
| Phân mảnh nội (Internal fragmentation) | `internal_frag` | KB | Số nguyên (`int`) | Số nguyên + `KB` (vd: `1 KB`) |
| Tỷ lệ sử dụng (Utilization) | `utilization` | Tỷ lệ `[0, 1]` | Số thực làm tròn 4 chữ số thập phân (vd: `0.7500`) | Phần trăm làm tròn 2 chữ số thập phân (vd: `75.00%`) |
| Số lần cấp phát thất bại (Alloc fail count) | `alloc_fail_count` | Lần | Số nguyên (`int`) | Số nguyên (vd: `0`) |

### 1.2. Phân biệt chỉ số tại một bước (Snapshot) và chỉ số tích lũy (Cumulative)

- **6 chỉ số trạng thái tại một bước (Snapshot):** `free_total`, `largest_free`, `external_frag`, `hole_count`, `internal_frag`, `utilization` được tính **độc lập tại thời điểm ngay sau khi kết thúc bước đó** từ danh sách block hiện hành. Khi có lệnh `FREE`, các chỉ số này có thể tăng hoặc giảm tùy cấu trúc hố mới.
- **1 chỉ số tích lũy (Cumulative):** `alloc_fail_count` được **cộng dồn từ Bước 1 đến bước hiện tại** mỗi khi một lệnh `ALLOC` trả về `FAIL_NO_SPACE`. Chỉ số này **không giảm** ở các bước sau (kể cả khi có `ALLOC` thành công hay `FREE` giải phóng bộ nhớ). Các lỗi nghiệp vụ khác (`ERR_DUP_PID`, `ERR_UNKNOWN_PID`) không làm tăng `alloc_fail_count`.

---

## 2. Kết quả tính tay trên `input/events_basic.csv`

### 2.1. Tóm tắt trạng thái bộ nhớ qua 10 bước (`memory_size = 100`, `min_split = 2`)

Ký hiệu block: `[start, end): PID (size)` hoặc `FREE (size)`.

| Bước | Sự kiện | First-Fit & Best-Fit | Worst-Fit |
|------|---------|----------------------|-----------|
| 1 | `ALLOC P1 10` | `[0,10): P1(10)`, `[10,100): FREE(90)` | Giống First-Fit |
| 2 | `ALLOC P2 20` | `[0,10): P1(10)`, `[10,30): P2(20)`, `[30,100): FREE(70)` | Giống First-Fit |
| 3 | `ALLOC P3 15` | `[0,10): P1(10)`, `[10,30): P2(20)`, `[30,45): P3(15)`, `[45,100): FREE(55)` | Giống First-Fit |
| 4 | `FREE P2` | `[0,10): P1(10)`, `[10,30): FREE(20)`, `[30,45): P3(15)`, `[45,100): FREE(55)` | Giống First-Fit |
| **5** | **`ALLOC P4 8`** | Chọn hố `[10,30)` (20 KB) → `[0,10): P1(10)`, `[10,18): P4(8)`, `[18,30): FREE(12)`, `[30,45): P3(15)`, `[45,100): FREE(55)` | Chọn hố `[45,100)` (55 KB) → `[0,10): P1(10)`, `[10,30): FREE(20)`, `[30,45): P3(15)`, `[45,53): P4(8)`, `[53,100): FREE(47)` |
| 6 | `FREE P1` | `[0,10): FREE(10)`, `[10,18): P4(8)`, `[18,30): FREE(12)`, `[30,45): P3(15)`, `[45,100): FREE(55)` | Gộp trái/phải → `[0,30): FREE(30)`, `[30,45): P3(15)`, `[45,53): P4(8)`, `[53,100): FREE(47)` |
| 7 | `ALLOC P5 12` | Chọn `[18,30)` (vừa khít 12 KB) → `[0,10): FREE(10)`, `[10,18): P4(8)`, `[18,30): P5(12)`, `[30,45): P3(15)`, `[45,100): FREE(55)` | Chọn `[53,100)` (47 KB) → `[0,30): FREE(30)`, `[30,45): P3(15)`, `[45,53): P4(8)`, `[53,65): P5(12)`, `[65,100): FREE(35)` |
| 8 | `ALLOC P6 30` | Chọn `[45,100)` (55 KB) → `[0,10): FREE(10)`, `[10,18): P4(8)`, `[18,30): P5(12)`, `[30,45): P3(15)`, `[45,75): P6(30)`, `[75,100): FREE(25)` | Chọn `[65,100)` (35 KB) → `[0,30): FREE(30)`, `[30,45): P3(15)`, `[45,53): P4(8)`, `[53,65): P5(12)`, `[65,95): P6(30)`, `[95,100): FREE(5)` |
| 9 | `FREE P3` | `[0,10): FREE(10)`, `[10,18): P4(8)`, `[18,30): P5(12)`, `[30,45): FREE(15)`, `[45,75): P6(30)`, `[75,100): FREE(25)` | Gộp trái `[0,30)` + `[30,45)` → `[0,45): FREE(45)`, `[45,53): P4(8)`, `[53,65): P5(12)`, `[65,95): P6(30)`, `[95,100): FREE(5)` |
| **10** | **`ALLOC P7 25`** | Chọn `[75,100)` (vừa khít 25 KB) → `[0,10): FREE(10)`, `[10,18): P4(8)`, `[18,30): P5(12)`, `[30,45): FREE(15)`, `[45,75): P6(30)`, `[75,100): P7(25)` | Chọn `[0,45)` (45 KB) → `[0,25): P7(25)`, `[25,45): FREE(20)`, `[45,53): P4(8)`, `[53,65): P5(12)`, `[65,95): P6(30)`, `[95,100): FREE(5)` |

### 2.2. Tính tay 7 chỉ số tại Bước 5 (`ALLOC P4 8` — bước chọn hố khác nhau)

Trước Bước 5, bộ nhớ có 2 hố: `[10, 30)` (`20` KB) và `[45, 100)` (`55` KB).
- **First-Fit & Best-Fit:** Chọn hố `[10, 30)` (`20` KB), tách còn hố `[18, 30)` (`12` KB) và hố `[45, 100)` (`55` KB).
  - `free_total` = `12 + 55 = 67` KB
  - `largest_free` = `max(12, 55) = 55` KB
  - `external_frag` = `1 - (55 / 67) = 0.1791` (`17.91%`)
  - `hole_count` = `2`
  - `internal_frag` = `0` KB
  - `utilization` = `(10 + 8 + 15) / 100 = 0.3300` (`33.00%`)
  - `alloc_fail_count` = `0`
- **Worst-Fit:** Chọn hố `[45, 100)` (`55` KB), tách còn hố `[10, 30)` (`20` KB) và hố `[53, 100)` (`47` KB).
  - `free_total` = `20 + 47 = 67` KB
  - `largest_free` = `max(20, 47) = 47` KB
  - `external_frag` = `1 - (47 / 67) = 0.2985` (`29.85%`)
  - `hole_count` = `2`
  - `internal_frag` = `0` KB
  - `utilization` = `(10 + 15 + 8) / 100 = 0.3300` (`33.00%`)
  - `alloc_fail_count` = `0`

### 2.3. Bảng kết quả 7 chỉ số ở trạng thái cuối (sau Bước 10)

| Chỉ số | First-Fit | Best-Fit | Worst-Fit | Ghi chú tính tay |
|--------|-----------|----------|-----------|------------------|
| `free_total` (KB) | `25` | `25` | `25` | FF/BF: `10 + 15`; WF: `20 + 5` |
| `largest_free` (KB) | `15` | `15` | `20` | FF/BF: `max(10, 15)`; WF: `max(20, 5)` |
| `external_frag` | `0.4000` (`40.00%`) | `0.4000` (`40.00%`) | `0.2000` (`20.00%`) | FF/BF: `1 - 15/25`; WF: `1 - 20/25` |
| `hole_count` | `2` | `2` | `2` | Đều còn 2 hố trống |
| `internal_frag` (KB) | `0` | `0` | `0` | Không có bước nào dư `< 2` (trừ vừa khít `rem = 0`) |
| `utilization` | `0.7500` (`75.00%`) | `0.7500` (`75.00%`) | `0.7500` (`75.00%`) | Tổng đã cấp = `75` KB / `100` KB |
| `alloc_fail_count` | `0` | `0` | `0` | Tất cả lệnh `ALLOC` đều thành công |

---

## 3. Các trường hợp biên (Edge Cases)

Tất cả ví dụ dưới đây dùng cấu hình `memory_size = 100` KB, `min_split = 2` KB.

### 3.1. Không còn hố trống nào (`free_total = 0`)
- **Kịch bản:** Bộ nhớ đang trống `[0, 100)`, thực hiện `ALLOC P1 100`.
- **Trạng thái sau lệnh:** `[0, 100): P1(100)` (không còn block `FREE`).
- **7 chỉ số:**
  - `free_total = 0`, `largest_free = 0`, `hole_count = 0`
  - `external_frag = 0.0000` (quy ước bằng `0` khi `free_total = 0` để tránh chia cho 0)
  - `internal_frag = 0`, `utilization = 1.0000` (`100.00%`), `alloc_fail_count = 0`

### 3.2. Phần dư nhỏ hơn ngưỡng tách (`rem < min_split`) vs. bằng ngưỡng tách (`rem == min_split`)
Giả sử trạng thái ban đầu có `[0, 90): P1(90)` và hố `[90, 100): FREE(10)`.

- **Trường hợp A — Phần dư nhỏ hơn ngưỡng (`rem = 1 < 2`):** Thực hiện `ALLOC P2 9`.
  - Vì `10 - 9 = 1 < min_split (2)`, cấp trọn hố `10` KB cho `P2` (`requested_size = 9`, `block.size = 10`).
  - Trạng thái: `[0, 90): P1(90)`, `[90, 100): P2(10)`.
  - Chỉ số: `free_total = 0`, `largest_free = 0`, `hole_count = 0`, `external_frag = 0.0000`, **`internal_frag = 1` KB**, `utilization = 1.0000`, `alloc_fail_count = 0`.
- **Trường hợp B — Phần dư bằng ngưỡng (`rem = 2 == 2`):** Thực hiện `ALLOC P2 8`.
  - Vì `10 - 8 = 2 >= min_split (2)`, **vẫn tách hố** thành `P2` (`8` KB) và hố mới (`2` KB).
  - Trạng thái: `[0, 90): P1(90)`, `[90, 98): P2(8)`, `[98, 100): FREE(2)`.
  - Chỉ số: `free_total = 2`, `largest_free = 2`, `hole_count = 1`, `external_frag = 0.0000`, **`internal_frag = 0` KB**, `utilization = 0.9800`, `alloc_fail_count = 0`.

### 3.3. Tổng bộ nhớ trống đủ nhưng không có hố phù hợp (`FAIL_NO_SPACE`)
- **Kịch bản:** Trạng thái hiện tại là `[0, 15): FREE(15)`, `[15, 85): P1(70)`, `[85, 100): FREE(15)` (tổng trống `30` KB, `alloc_fail_count` trước đó là `0`). Thực hiện `ALLOC P2 20`.
- **Kết quả:** `largest_free = 15 < 20` nên trả về `FAIL_NO_SPACE` dù `free_total = 30 >= 20` (biểu hiện trực tiếp của phân mảnh ngoại). Danh sách block giữ nguyên.
- **7 chỉ số sau bước này:**
  - `free_total = 30`, `largest_free = 15`, `external_frag = 0.5000` (`50.00%`)
  - `hole_count = 2`, `internal_frag = 0`, `utilization = 0.7000` (`70.00%`)
  - **`alloc_fail_count = 1`** (tăng `+1` và giữ nguyên giá trị tích lũy này ở các bước tiếp theo).

### 3.4. Giải phóng (`FREE`) block có phân mảnh nội
- **Kịch bản:** Tiếp theo Trường hợp 3.2A, trạng thái trước khi giải phóng là `[0, 90): P1(90)`, `[90, 100): P2(10)` (trong đó `P2` có `requested_size = 9`, `block.size = 10`, `internal_frag = 1` KB). Thực hiện `FREE P2`.
- **Kết quả:** Toàn bộ `10` KB của block `P2` (bao gồm cả phần yêu cầu `9` KB và phần phân mảnh nội `1` KB) được chuyển thành vùng trống `[90, 100): FREE(10)`. Phần `internal_frag` của `P2` bị xóa bỏ.
- **7 chỉ số sau lệnh `FREE P2`:**
  - `free_total = 10`, `largest_free = 10`, `external_frag = 0.0000`
  - `hole_count = 1`, **`internal_frag = 0` KB** (giảm từ `1` về `0`), `utilization = 0.9000` (`90.00%`), `alloc_fail_count = 0`.
