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
| | File cấu hình: [ input/memory_config.csv        ] [Chọn file...]  (memory_size=100, min_split=2) |
| | File sự kiện:  [ input/events_basic.csv         ] [Chọn file...]  (Đã nạp: 10 sự kiện)        |
| | Chiến lược:    (o) First-Fit   ( ) Best-Fit   ( ) Worst-Fit                                   |
| +----------------------------------------------------------------------------------------------+ |
| +-- ĐIỀU KHIỂN MÔ PHỎNG -----------------------------------------------------------------------+ |
| | [|< Đặt lại]  [>| Bước tiếp]  [>> Chạy hết]  [|| Tạm dừng]   Tốc độ: [---o------] 500ms/bước | |
| | Tiến độ: Step 4 / 10   | Sự kiện hiện tại: Step 4: FREE P2 -> OK (start=10, size=20)         | |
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
+-- MEMORY MAP [0 .. 100 KB] --------------------------------------------------------------------+
| 0        10                 30             45                                                100 |
| +--------+------------------+--------------+---------------------------------------------------+ |
| |   P1   |       FREE       |      P3      |                       FREE                        | |
| |  10KB  |       20KB       |     15KB     |                       55KB                        | |
| +--------+------------------+--------------+---------------------------------------------------+ |
| Chú thích: [■ Đã cấp phát]  [□ Hố trống (FREE)]  [▨ Internal Frag]  [▣ Khối vừa thao tác]       |
| Chi tiết block đang chọn: Start = 10 KB | Size = 20 KB | Trạng thái = FREE (vừa giải phóng P2)   |
+--------------------------------------------------------------------------------------------------+
| +-- DANH SÁCH BLOCK HIỆN TẠI -----------------+ +-- NHẬT KÝ SỰ KIỆN (TRACE LOG) ---------------+ |
| | Start | Size | Trạng thái | PID | Int.Frag  | | Step | Op    | PID | Size | Kết quả | Start  | |
| |-------|------|------------|-----|---------- | |------|-------|-----|------|---------|--------| |
| | 0     | 10   | ALLOC      | P1  | 0         | | 1    | ALLOC | P1  | 10   | OK      | 0      | |
| | 10    | 20   | FREE       | -   | 0         | | 2    | ALLOC | P2  | 20   | OK      | 10     | |
| | 30    | 15   | ALLOC      | P3  | 0         | | 3    | ALLOC | P3  | 15   | OK      | 30     | |
| | 45    | 55   | FREE       | -   | 0         | | 4    | FREE  | P2  | -    | OK      | 10     | |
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
+-- BẢNG CHỈ SỐ THỜI GIAN THỰC (Strategy: First-Fit | Step 4/10) ---------------------------------+
| +-------------------------------+------------------+-------------------------------------------+ |
| | Chỉ số                        | Giá trị          | Giải thích / Công thức                    | |
| +-------------------------------+------------------+-------------------------------------------+ |
| | Free total                    | 75 KB            | Tổng kích thước các hố trống              | |
| | Largest free block            | 55 KB            | Kích thước hố trống lớn nhất              | |
| | External fragmentation        | 26.67% (0.2667)  | 1 - largest_free / free_total             | |
| | Số hố (Hole count)            | 2                | Số lượng block FREE hiện có               | |
| | Internal fragmentation        | 0 KB             | Tổng (block_cấp_phát - size_xin)          | |
| | Utilization                   | 25.00%           | used / memory_size                        | |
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
| Nguồn dữ liệu: input/memory_config.csv (100 KB, min_split=2) | input/events_basic.csv (10 bước)  |
| [Chạy so sánh 3 chiến lược]   [Xuất summary.csv]   [Xuất tất cả trace CSV (3 file)]              |
+--------------------------------------------------------------------------------------------------+
| +-- BẢNG SO SÁNH CHỈ SỐ CUỐI CÙNG (tương ứng output/summary.csv) ------------------------------+ |
| | Chiến lược | Free total | Largest free | Ext. Frag | Số hố | Int. Frag | Utilization | Fails | |
| |------------|------------|--------------|-----------|-------|-----------|-------------|-------| |
| | First-Fit  | 25 KB      | 15 KB        | 40.00%    | 2     | 0 KB      | 75.00%      | 0     | |
| | Best-Fit   | 25 KB      | 15 KB        | 40.00%    | 2     | 0 KB      | 75.00%      | 0     | |
| | Worst-Fit  | 25 KB      | 20 KB        | 20.00%    | 2     | 0 KB      | 75.00%      | 0     | |
| +----------------------------------------------------------------------------------------------+ |
| +-- MEMORY MAP TRẠNG THÁI CUỐI CÙNG CỦA 3 CHIẾN LƯỢC ------------------------------------------+ |
| | First-Fit: [FREE 10][ P4 8 ][ P5 12 ][FREE 15][       P6 30       ][     P7 25      ]        | |
| | Best-Fit:  [FREE 10][ P4 8 ][ P5 12 ][FREE 15][       P6 30       ][     P7 25      ]        | |
| | Worst-Fit: [     P7 25      ][  FREE 20  ][ P4 8 ][ P5 12 ][       P6 30       ][FREE 5]     | |
| +----------------------------------------------------------------------------------------------+ |
| Nhận xét nhanh: Chiến lược ít phân mảnh ngoại nhất: Worst-Fit (20.00%) | Cả 3 đều 0 fail        |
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

---

## 5. Thiết kế luồng xử lý, ánh xạ dữ liệu và xử lý lỗi (Tuần 2 — Issue `#14`)

Phần này bổ sung đặc tả giao tiếp giữa giao diện Tkinter (`src/gui/`) với lớp đọc/ghi CSV (`src/io/`) và lõi thuật toán (`src/core/`). Giao diện **không** tự tính cấp phát hay chỉ số, chỉ gửi lệnh và render lại dữ liệu nhận được.

### 5.1. Luồng điều khiển: chọn CSV, chọn chiến lược, chạy, đặt lại và xuất CSV

```text
[Người dùng]
   │
   ├──(1) Chọn CSV (memory_config.csv, events_*.csv)
   │        └──▶ src/io/csv_reader.py kiểm tra cột & kiểu dữ liệu
   │               ├── Sai định dạng ──▶ Hiện messagebox.showerror(tên file + số dòng)
   │               │                     Giữ nguyên dữ liệu & trạng thái hiện tại
   │               └── Hợp lệ ─────────▶ Lưu config + danh sách events; Reset về Step 0
   │                                     Mở khóa nút [Bước tiếp], [Chạy hết], [So sánh 3 chiến lược]
   │
   ├──(2) Chọn chiến lược (First-Fit / Best-Fit / Worst-Fit)
   │        └──▶ Nếu đang ở Step > 0: hỏi xác nhận rồi Reset về Step 0
   │             Khởi tạo bộ cấp phát mới với strategy đã chọn
   │
   ├──(3) Chạy một bước [Bước tiếp]
   │        └──▶ Nếu chưa hết events: gọi allocator.step(events[idx])
   │               └──▶ Nhận (StepResult, blocks, metrics)
   │                    ──▶ Cập nhật Memory Map + Bảng block + Trace Log + Bảng chỉ số
   │
   ├──(4) Chạy hết [Chạy hết] / Tạm dừng [Tạm dừng]
   │        ├── [Chạy hết] ──▶ Bật cờ is_running = True, khóa nút [Bước tiếp]/[Chạy hết]
   │        │                  Lặp bằng root.after(delay_ms, run_next_step)
   │        │                  Dừng khi bấm [Tạm dừng] hoặc idx == len(events)
   │        └── [Tạm dừng] ──▶ root.after_cancel(job_id), is_running = False
   │                           Mở khóa lại [Bước tiếp], [Chạy hết] (nếu chưa hết sự kiện)
   │
   ├──(5) Đặt lại [Đặt lại]
   │        └──▶ Hủy timer after (nếu đang chạy)
   │             Khởi tạo lại 1 block FREE [0, memory_size), idx = 0
   │             Xóa Trace Log, xóa banner cảnh báo, vẽ lại Memory Map & reset Bảng chỉ số
   │
   └──(6) Xuất CSV ([Xuất Trace CSV] / [Xuất Summary] / Tab So sánh)
            └──▶ Kiểm tra đã có lịch sử chạy (hoặc chạy so sánh 3 chiến lược)
                 Gọi src/io/csv_writer.py ghi output/trace_<strategy>.csv và/hoặc output/summary.csv
                 Hiện thông báo đường dẫn file đã lưu trên Status Bar / messagebox.showinfo
```

---

### 5.2. Ánh xạ dữ liệu một bước vào giao diện (trạng thái mẫu Step 4)

Xét trạng thái mẫu ngay sau **Step 4 (`FREE P2`)** của `input/events_basic.csv` với `input/memory_config.csv` (`memory_size = 100`, `min_split = 2`, chiến lược `First-Fit`):

#### Dữ liệu lõi trả về sau Step 4
1. **Kết quả bước (`StepResult`):**
   `step = 4, op = "FREE", pid = "P2", size = None, result = "OK", block_start = 10, block_size = 20`
2. **Danh sách khối bộ nhớ (`blocks`, đã sắp theo `start`):**
   - `Block(start=0,  size=10, pid="P1",   requested_size=10)` *(block đã cấp)*
   - `Block(start=10, size=20, pid="FREE", requested_size=0)`  *(block trống vừa giải phóng)*
   - `Block(start=30, size=15, pid="P3",   requested_size=15)` *(block đã cấp)*
   - `Block(start=45, size=55, pid="FREE", requested_size=0)`  *(block trống)*
3. **Chỉ số (`metrics`):**
   `free_total = 75`, `largest_free = 55`, `external_frag = 0.2667`, `hole_count = 2`, `internal_frag = 0`, `utilization = 0.25`, `alloc_fail_count = 0`.

#### Bảng ánh xạ sang từng thành phần giao diện

| Thành phần GUI | Dữ liệu đầu vào từ lõi | Cách hiển thị & quy tắc vẽ |
|---|---|---|
| **Memory Map (`tk.Canvas`)** | `memory_size` và từng `Block` trong `blocks` | Tính tọa độ pixel ngang trên vùng vẽ rộng `W`:<br>`x0 = margin + (block.start / memory_size) * W`<br>`x1 = margin + ((block.start + block.size) / memory_size) * W`<br>• `pid == "FREE"`: nền xám nhạt, viền nét đứt, nhãn `FREE\n20KB`.<br>• `pid != "FREE"`: tô màu theo `pid`, nhãn `P1\n10KB`.<br>• Nếu `block.pid != "FREE" and block.size > block.requested_size`: vẽ phần gạch chéo ở mép phải block tương ứng `internal_frag` và ghi `(+X IF)` (hai hố `20 KB` và `55 KB` có `requested_size = 0`, nên tại bước 4 có `0 KB` gạch chéo).<br>• Block vừa thao tác ở `StepResult` (`start=10, size=20`): viền đậm nổi bật.<br>• Nếu block quá hẹp (`x1 - x0 < 36 px`): ẩn nhãn dài, chỉ hiển thị đầy đủ khi click/hover. |
| **Bảng danh sách block (`ttk.Treeview`)** | Danh sách `blocks` | Mỗi `Block` là 1 dòng:<br>`Start = block.start`, `Size = block.size`, `Trạng thái = "FREE"` hoặc `"ALLOC"`, `PID = "-" nếu FREE else block.pid`, `Int.Frag = 0 nếu FREE else (block.size - block.requested_size)`. |
| **Nhật ký sự kiện (`ttk.Treeview`)** | `StepResult` vừa thực thi | Nối thêm 1 dòng vào cuối bảng: `(4, "FREE", "P2", "-", "OK", 10)` và gọi `tree.see(item_id)` để cuộn tới dòng mới nhất. |
| **Bảng chỉ số (`ttk.Treeview`)** | `metrics` (7 trường) | Cập nhật đúng 7 hàng: `75 KB`, `55 KB`, `26.67% (0.2667)`, `2`, `0 KB`, `25.00%`, `0`. |
| **Màn hình So sánh (`Compare View`)** | Chạy độc lập 3 chiến lược trên cùng `(config, events)` | Khởi tạo 3 phiên chạy từ bộ nhớ trống `[0, 100)`:<br>• **Ví dụ ở bước 4:** cả ba chiến lược (`First-Fit`, `Best-Fit`, `Worst-Fit`) đều có 3 thanh Memory Map giống nhau là `[P1 10][FREE 20][P3 15][FREE 55]` và cùng 7 chỉ số như dòng trên (`75 KB`, `55 KB`, `26.67% (0.2667)`, `2`, `0 KB`, `25.00%`, `0`).<br>• **Kết quả cuối bước 10 (`summary.csv`):** bảng so sánh lấy `metrics` cuối cùng của từng chiến lược điền 3 dòng tương ứng `output/summary.csv`; 3 thanh Memory Map song song truyền danh sách `blocks` cuối cùng của từng chiến lược vào cùng component `MemoryMapCanvas` (`src/gui/memory_map.py`) để vẽ cùng tỷ lệ `[0, 100)`. |

---

### 5.3. Phân biệt lỗi định dạng CSV với lỗi sự kiện `ALLOC`/`FREE`, trạng thái lỗi và hết sự kiện

| Tiêu chí | Lỗi định dạng CSV (`src/io/csv_reader.py`) | Lỗi sự kiện `ALLOC`/`FREE` (`src/core/allocator.py`) |
|---|---|---|
| **Thời điểm xảy ra** | Ngay lúc người dùng chọn file CSV đầu vào. | Trong lúc mô phỏng từng bước (`Step` hoặc `Run All`). |
| **Ví dụ điển hình** | Thiếu cột, sai tên cột, `memory_size <= 0`, `step` không tăng dần từ 1, `ALLOC` thiếu/âm `size`, `op` không thuộc `{ALLOC, FREE}`. | `FAIL_NO_SPACE` (không đủ hố trống hoặc vượt `memory_size`), `ERR_DUP_PID` (`ALLOC` trùng `pid` đang giữ vùng), `ERR_UNKNOWN_PID` (`FREE` `pid` không tồn tại). |
| **Ảnh hưởng dữ liệu** | **Từ chối nạp file mới.** Giữ nguyên cấu hình/trạng thái mô phỏng trước đó (nếu chưa nạp file nào thì giữ trạng thái chưa sẵn sàng). | **Đây là kết quả hợp lệ của mô phỏng.** Không dừng chương trình; giữ nguyên danh sách `blocks` và `internal_frag`, vẫn ghi dòng trace với mã lỗi tương ứng. |
| **Hiển thị trên GUI** | Mở `messagebox.showerror` ghi rõ **tên file** và **số dòng bị lỗi** (kèm lý do); cập nhật Status Bar `Lỗi đọc CSV`. | Hiện **banner cảnh báo màu đỏ/cam** phía trên Memory Map nêu rõ mã lỗi (ví dụ dữ liệu giả định trên bộ nhớ 100 KB: `ALLOC P6 101 -> FAIL_NO_SPACE`); dòng trace mới tô màu cảnh báo; riêng `FAIL_NO_SPACE` làm tăng `Alloc fail count` và đổi màu chữ ô chỉ số này. |

#### Trạng thái giao diện khi gặp lỗi và khi hết sự kiện

1. **Khi gặp lỗi sự kiện (`FAIL_NO_SPACE` / `ERR_DUP_PID` / `ERR_UNKNOWN_PID`):**
   - Memory Map không đổi bố cục block (không có block mới nào được cấp phát hay giải phóng).
   - **Khi đang chạy tự động (`Chạy hết` / `Run All`):** vẫn ghi nhật ký, hiện banner cảnh báo và tiếp tục chạy bước kế tiếp; **giữ nguyên trạng thái khóa (`state="disabled"`) của hai nút `Bước tiếp` và `Chạy hết`** cho đến khi người dùng bấm `Tạm dừng` hoặc chạy hết sự kiện.
   - **Khi đang chạy thủ công (`Bước tiếp` / `Step`):** hai nút `Bước tiếp` và `Chạy hết` **vẫn dùng được** nếu vẫn còn sự kiện chưa chạy.
2. **Khi đã chạy hết danh sách sự kiện (`idx == len(events)`):**
   - Nếu đang ở chế độ `Run All`: dừng bộ hẹn giờ `root.after`, đặt `is_running = False`.
   - Khóa (`state="disabled"`) hai nút `Bước tiếp` và `Chạy hết` để tránh bấm quá số bước; đồng thời khóa nút `Tạm dừng`.
   - Giữ trạng thái bật (`state="normal"`) cho nút `Đặt lại` (để chạy lại từ đầu) và các nút `Xuất Trace CSV`, `Xuất Summary`.
   - Thanh trạng thái (Status Bar) hiển thị: `Hoàn tất mô phỏng (10/10 bước) — Sẵn sàng xuất CSV`.
