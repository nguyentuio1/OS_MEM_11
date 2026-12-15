# Thiết kế lựa chọn thư viện GUI và Wireframe — OS_MEM_11

Tài liệu này mô tả lựa chọn thư viện giao diện đồ họa (GUI) và bản phác thảo wireframe cho các màn hình/khu vực chính của ứng dụng mô phỏng cấp phát vùng nhớ liên tục **OS_MEM_11** (First-Fit, Best-Fit, Worst-Fit), phục vụ Issue `#5`.

---

## 1. Lựa chọn thư viện GUI và lý do

### 1.1. Lựa chọn chính thức: **Python 3 + Tkinter (`tkinter` & `tkinter.ttk`)**

Phù hợp với quyết định kỹ thuật của nhóm (Python 3 trên Windows, kiểm thử bằng `pytest`), lớp giao diện `src/gui/` sử dụng **Tkinter** (kèm `tkinter.ttk`, `tkinter.filedialog`, `tkinter.messagebox`).

### 1.2. Lý do lựa chọn

1. **Có sẵn trong thư viện chuẩn Python (Zero external runtime dependency):**
   - Cài đặt Python 3 là có sẵn Tkinter, không phát sinh lỗi xung đột phiên bản thư viện hay kích thước gói cài đặt lớn khi chấm bài hoặc chạy trên máy các thành viên.
2. **Đáp ứng đầy đủ bài toán trực quan hóa bộ nhớ liên tục:**
   - Widget `tk.Canvas` cho phép vẽ thanh **Memory Map** tỷ lệ chính xác theo địa chỉ `[0, memory_size)`, tô màu phân biệt khối đã cấp phát (`pid`), hố trống (`FREE`), phần phân mảnh nội (`internal_frag`), cũng như highlight khối vừa thay đổi ở từng bước.
   - Widget `ttk.Treeview` phù hợp để hiển thị **bảng danh sách block**, **nhật ký trace sự kiện**, và **bảng so sánh 3 chiến lược**.
   - `ttk.Notebook` cho phép tổ chức gọn gàng hai chế độ làm việc chính: **Mô phỏng từng bước (Simulator)** và **So sánh 3 chiến lược (Compare View)**.
3. **Tách biệt rõ ràng với lõi thuật toán (`src/core/`) và đọc/ghi CSV (`src/io/`):**
   - Tkinter chạy theo mô hình event-driven đơn giản, giúp `src/gui/` chỉ đóng vai trò nhận đầu vào từ người dùng, gọi API của `src/core/` & `src/io/`, rồi render lại trạng thái. Không chứa logic cấp phát hay tính chỉ số trong GUI.
4. **Phù hợp tiến độ 8 tuần của nhóm 5 người:**
   - Đường cong học tập thấp, dễ code và dễ review chéo trong Tuần 5, giảm rủi ro trễ hạn so với các framework nặng hơn.

### 1.3. So sánh nhanh với các phương án khác

| Tiêu chí | **Tkinter (`ttk` + `Canvas`)** | PySide6 / PyQt6 | CustomTkinter |
|---|---|---|---|
| Cài đặt & đóng gói | Có sẵn trong Python | Cần `pip install`, gói nặng | Cần cài thêm package ngoài |
| Vẽ Memory Map tỷ lệ | `tk.Canvas` rất linh hoạt | `QGraphicsView` mạnh nhưng phức tạp | Vẫn dựa trên `tk.Canvas` |
| Độ phức tạp code | Thấp, dễ đọc & review | Cao hơn (signal/slot, QModel) | Trung bình |
| Phù hợp phạm vi OS_MEM_11 | **Rất phù hợp (đã chốt)** | Dư thừa cho bài tập 8 tuần | Không cần thiết |

---

## 2. Tổng quan bố cục ứng dụng

Ứng dụng sử dụng cửa sổ chính kích thước mặc định `1200 × 760` (tối thiểu `1024 × 680`), chia thành:
- **Thanh tiêu đề & Tab điều hướng (`ttk.Notebook`):**
  - Tab 1: **Mô phỏng (Simulation)** — gồm Khu vực 1 (Nhập CSV & Điều khiển), Khu vực 2 (Memory Map & Nhật ký từng bước), Khu vực 3 (Bảng chỉ số thời gian thực).
  - Tab 2: **So sánh 3 chiến lược (Compare View)** — Khu vực/Màn hình 4 chạy độc lập First-Fit, Best-Fit, Worst-Fit trên cùng bộ dữ liệu và xuất kết quả.
- **Thanh trạng thái (Status Bar) dưới cùng:** hiển thị đường dẫn file đang nạp, bước hiện tại (`Step k / N`), trạng thái thực thi (`Sẵn sàng` / `Đang chạy` / `Hoàn tất` / `Lỗi CSV`).

---

## 3. Wireframe các màn hình & khu vực chính

### 3.1. Khu vực 1 — Nhập/Chọn CSV, Cấu hình & Điều khiển mô phỏng

**Mục đích:** Cho phép người dùng nạp file `memory_config.csv` và `events_*.csv`, kiểm tra lỗi định dạng đầu vào, chọn chiến lược cấp phát và điều khiển tiến trình chạy.

```text
+--------------------------------------------------------------------------------------------------+
| [Tab: Mô phỏng]  [Tab: So sánh 3 chiến lược]                                           OS_MEM_11 |
+--------------------------------------------------------------------------------------------------+
| +-- NGUỒN DỮ LIỆU & CẤU HÌNH ------------------------------------------------------------------+ |
| | File cấu hình: [ input/memory_config.csv        ] [Chọn file...]  (memory_size=1024, min_split=4)|
| | File sự kiện:  [ input/events_basic.csv         ] [Chọn file...]  (Đã nạp: 12 sự kiện)        |
| | Chiến lược:    (o) First-Fit   ( ) Best-Fit   ( ) Worst-Fit                                   |
| +----------------------------------------------------------------------------------------------+ |
| +-- ĐIỀU KHIỂN MÔ PHỎNG -----------------------------------------------------------------------+ |
| | [|< Đặt lại]  [>| Bước tiếp]  [>> Chạy hết]  [|| Tạm dừng]   Tốc độ: [---o------] 500ms/bước | |
| | Tiến độ: Step 4 / 12   | Sự kiện hiện tại: Step 4: ALLOC P3 256 -> OK (start=256, size=256) | |
| |                                                              [Xuất Trace CSV] [Xuất Summary] | |
| +----------------------------------------------------------------------------------------------+ |
```

**Thành phần & hành vi chính:**
- **Chọn file CSV (`filedialog.askopenfilename`):**
  - Nạp `memory_config.csv` (`memory_size`, `min_split`) và `events_*.csv` (`step,op,pid,size`).
  - Nếu file CSV sai cột, thiếu giá trị hoặc sai kiểu dữ liệu, hiển thị hộp thoại `messagebox.showerror` ghi rõ **tên file và số dòng bị lỗi** (theo đặc tả `src/io/csv_reader.py`).
- **Chọn chiến lược:** Radio button chọn 1 trong 3 chiến lược (`First-Fit`, `Best-Fit`, `Worst-Fit`). Khi đổi chiến lược ở trạng thái đang chạy, hỏi xác nhận hoặc tự reset về bước 0.
- **Nút điều khiển:**
  - `Đặt lại (Reset)`: đưa bộ nhớ về 1 hố trống `[0, memory_size)`, bước `0`.
  - `Bước tiếp (Step)`: thực thi đúng 1 sự kiện tiếp theo và cập nhật Memory Map + Bảng chỉ số + Nhật ký.
  - `Chạy hết (Run All)` / `Tạm dừng (Pause)`: tự động lặp từng bước theo thanh trượt tốc độ (`100ms` – `1500ms`) bằng `root.after(...)` để không treo giao diện.
- **Xuất CSV (`filedialog.asksaveasfilename` hoặc lưu thẳng vào `output/`):**
  - `Xuất Trace CSV`: xuất `output/trace_<strategy>.csv` đúng 12 cột theo `docs/spec.md`.
  - `Xuất Summary`: xuất `output/summary.csv`.

---

### 3.2. Khu vực 2 — Trực quan hóa Memory Map & Nhật ký từng bước

**Mục đích:** Hiển thị trực quan toàn bộ dải bộ nhớ `[0, memory_size)` theo từng bước, giúp quan sát ngay vị trí cấp phát, hố trống, hiện tượng gộp hố (coalesce) và phân mảnh nội/ngoại.

```text
+-- MEMORY MAP [0 .. 1024 KB] -------------------------------------------------------------------+
| 0         128       256            512                                                    1024 |
| +---------+---------+--------------+-----------------------------------------------------------+ |
| |  FREE   |   P2    |      P3      |                           FREE                            | |
| |  128KB  |  128KB  |    256KB     |                          512KB                            | |
| +---------+---------+--------------+-----------------------------------------------------------+ |
| Chú thích: [■ Đã cấp phát]  [□ Hố trống (FREE)]  [▨ Internal Frag]  [▣ Khối vừa thao tác]       |
| Chi tiết block đang chọn: Start = 256 KB | Size = 256 KB | Trạng thái = ALLOC (P3, xin 256 KB)   |
+--------------------------------------------------------------------------------------------------+
| +-- DANH SÁCH BLOCK HIỆN TẠI -----------------+ +-- NHẬT KÝ SỰ KIỆN (TRACE LOG) ---------------+ |
| | Start | Size | Trạng thái | PID | Int.Frag  | | Step | Op    | PID | Size | Kết quả | Start  | |
| |-------|------|------------|-----|---------- | |------|-------|-----|------|---------|--------| |
| | 0     | 128  | FREE       | -   | 0         | | 1    | ALLOC | P1  | 128  | OK      | 0      | |
| | 128   | 128  | ALLOC      | P2  | 0         | | 2    | ALLOC | P2  | 128  | OK      | 128    | |
| | 256   | 256  | ALLOC      | P3  | 0         | | 3    | FREE  | P1  | -    | OK      | 0      | |
| | 512   | 512  | FREE       | -   | 0         | | 4    | ALLOC | P3  | 256  | OK      | 256    | |
| +---------------------------------------------+ +----------------------------------------------+ |
```

**Thành phần & hành vi chính:**
- **Thanh Memory Map (`tk.Canvas`):**
  - Chiều rộng mỗi hình chữ nhật tỷ lệ thuận với `block.size / memory_size` (có kích thước hiển thị tối thiểu hoặc nhãn rút gọn khi block quá nhỏ, kèm tooltip/click để xem thông số chính xác).
  - Màu sắc phân biệt:
    - Khối `ALLOC`: tô màu theo `pid` (bảng màu dịu, dễ phân biệt).
    - Hố trống `FREE`: nền trắng/xám nhạt viền nét đứt.
    - Phần phân mảnh nội (`dư < min_split`): phần gạch chéo hoặc viền phụ ở cuối khối `ALLOC` kèm ghi chú `(+X IF)`.
    - Khối vừa được cấp phát hoặc hố vừa được gộp ở bước hiện tại: viền đậm nổi bật.
  - Nếu bước hiện tại là `FAIL_NO_SPACE`, `ERR_DUP_PID`, hoặc `ERR_UNKNOWN_PID`: hiển thị banner cảnh báo đỏ ngay phía trên Memory Map, trạng thái bộ nhớ giữ nguyên.
- **Bảng danh sách block & Nhật ký sự kiện (`ttk.Treeview`):**
  - Cập nhật đồng bộ sau mỗi bước; dòng sự kiện mới nhất được tự động cuộn tới (`see()`) và highlight.

---

### 3.3. Khu vực 3 — Bảng chỉ số thời gian thực (Metrics Panel)

**Mục đích:** Theo dõi đầy đủ 7 chỉ số đánh giá theo `docs/spec.md` tại bước mô phỏng hiện tại.

```text
+-- BẢNG CHỈ SỐ THỜI GIAN THỰC (Strategy: First-Fit | Step 4/12) ---------------------------------+
| +-------------------------------+------------------+-------------------------------------------+ |
| | Chỉ số                        | Giá trị          | Giải thích / Công thức                    | |
| +-------------------------------+------------------+-------------------------------------------+ |
| | Free total                    | 640 KB           | Tổng kích thước các hố trống              | |
| | Largest free block            | 512 KB           | Kích thước hố trống lớn nhất              | |
| | External fragmentation        | 20.00% (0.2000)  | 1 - largest_free / free_total             | |
| | Số hố (Hole count)            | 2                | Số lượng block FREE hiện có               | |
| | Internal fragmentation        | 0 KB             | Tổng (block_cấp_phát - size_xin)          | |
| | Utilization                   | 37.50%           | used / memory_size                        | |
| | Alloc fail count              | 0                | Số lần ALLOC trả về FAIL_NO_SPACE         | |
| +-------------------------------+------------------+-------------------------------------------+ |
+--------------------------------------------------------------------------------------------------+
```

**Ghi chú hiển thị:**
- Khi `free_total == 0`, `External fragmentation` hiển thị `0.00% (0.0000)` theo đúng quy ước trong `docs/spec.md`.
- Nếu có sự kiện thất bại (`Alloc fail count > 0`), giá trị ô `Alloc fail count` đổi màu chữ cảnh báo (đỏ/cam) để người dùng dễ nhận biết.

---

### 3.4. Màn hình 4 — So sánh 3 chiến lược (`Compare View`)

**Mục đích:** Chạy lại cả 3 chiến lược (**First-Fit**, **Best-Fit**, **Worst-Fit**) từ trạng thái bộ nhớ trống ban đầu trên cùng `memory_config.csv` và `events_*.csv`, giúp đối chiếu trực tiếp hiệu quả sử dụng bộ nhớ và phân mảnh.

```text
+--------------------------------------------------------------------------------------------------+
| [Tab: Mô phỏng]  [Tab: So sánh 3 chiến lược]                                           OS_MEM_11 |
+--------------------------------------------------------------------------------------------------+
| Nguồn dữ liệu: input/memory_config.csv (1024 KB, min_split=4) | input/events_basic.csv (12 bước) |
| [Chạy so sánh 3 chiến lược]   [Xuất summary.csv]   [Xuất tất cả trace CSV (3 file)]              |
+--------------------------------------------------------------------------------------------------+
| +-- BẢNG SO SÁNH CHỈ SỐ CUỐI CÙNG (tương ứng output/summary.csv) ------------------------------+ |
| | Chiến lược | Free total | Largest free | Ext. Frag | Số hố | Int. Frag | Utilization | Fails | |
| |------------|------------|--------------|-----------|-------|-----------|-------------|-------| |
| | First-Fit  | 384 KB     | 256 KB       | 33.33%    | 3     | 4 KB      | 62.50%      | 0     | |
| | Best-Fit   | 384 KB     | 320 KB       | 16.67%    | 2     | 2 KB      | 62.50%      | 0     | |
| | Worst-Fit  | 384 KB     | 192 KB       | 50.00%    | 4     | 6 KB      | 62.50%      | 1     | |
| +----------------------------------------------------------------------------------------------+ |
| +-- MEMORY MAP TRẠNG THÁI CUỐI CÙNG CỦA 3 CHIẾN LƯỢC ------------------------------------------+ |
| | First-Fit: [  P1  ][FREE][  P3  ][  P4  ][   FREE   ][  P5  ][     FREE     ]                | |
| | Best-Fit:  [  P1  ][  P4  ][FREE][  P3  ][  P5  ][          FREE          ]                 | |
| | Worst-Fit: [  P1  ][FREE][  P3  ][FREE][  P4  ][FREE][  P5  ][    FREE     ]                 | |
| +----------------------------------------------------------------------------------------------+ |
| Nhận xét nhanh: Chiến lược ít phân mảnh ngoại nhất: Best-Fit (16.67%) | Ít fail nhất: First/Best |
+--------------------------------------------------------------------------------------------------+
```

**Thành phần & hành vi chính:**
- **Nút `Chạy so sánh 3 chiến lược`:** khởi tạo 3 phiên mô phỏng độc lập với cùng cấu hình và danh sách sự kiện, chạy đến hết và điền bảng kết quả.
- **Bảng so sánh (`ttk.Treeview`):** cột khớp với `output/summary.csv`; có thể highlight chiến lược có `External fragmentation` thấp nhất hoặc `Alloc fail count` thấp nhất.
- **Mini Memory Map song song (3 `tk.Canvas` xếp dọc):** đặt cùng tỷ lệ `[0, memory_size)` để người dùng nhìn thấy ngay sự khác biệt về độ phân mảnh (số hố và vị trí hố lớn nhất) giữa 3 chiến lược.
- **Xuất kết quả:** cho phép xuất `output/summary.csv` và xuất đồng loạt `trace_first_fit.csv`, `trace_best_fit.csv`, `trace_worst_fit.csv`.

---

## 4. Ánh xạ sang cấu trúc mã nguồn `src/gui/`

Theo kiến trúc dự kiến trong `docs/spec.md`, các khu vực trên được tổ chức thành các module nhỏ gọn trong `src/gui/`:

| Module | Trách nhiệm chính |
|---|---|
| `src/gui/app.py` | Cửa sổ chính Tkinter, `ttk.Notebook`, Khu vực 1 (chọn CSV, chọn chiến lược, điều khiển Step/Run/Pause/Reset, xuất CSV), Khu vực 3 (bảng chỉ số), điều phối lời gọi sang `src/core/` và `src/io/`. |
| `src/gui/memory_map.py` | Component `tk.Canvas` tái sử dụng để vẽ Memory Map (dùng cho cả Khu vực 2 ở Tab Mô phỏng và 3 thanh mini map ở Tab So sánh), xử lý click/hover xem chi tiết block. |
| `src/gui/compare_view.py` | Giao diện Màn hình 4 (Tab So sánh 3 chiến lược), bảng tổng hợp chỉ số, 3 thanh Memory Map song song và nút xuất `summary.csv` / trace CSV. |
