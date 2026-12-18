# Đặc tả OS_MEM_11

## 1. Bài toán và mô hình (Q1)

Mỗi tiến trình có mã `pid` và có thể yêu cầu một vùng nhớ liên tục. Một khối nhớ
(block) chưa cấp phát được gọi là hố trống. Mỗi bước mô phỏng xử lý một sự kiện,
sau đó ghi lại các khối đang sử dụng và các hố còn trống.

Bộ nhớ chính là **một dải liên tục** `[0, memory_size)` đơn vị (KB), chia động (variable partition).
Trạng thái = danh sách block sắp tăng dần theo địa chỉ, mỗi block `(start, size, pid | FREE, requested_size)`:
- Với block trống (`FREE`): `requested_size = 0`.
- Với block đã cấp phát (`pid`): `requested_size` là kích thước tiến trình xin ban đầu (phục vụ tính `internal_frag = size - requested_size` khi áp dụng `min_split`).
- Trạng thái khởi tạo gồm đúng 1 hố duy nhất: `(start=0, size=memory_size, FREE, requested_size=0)`.

Hai sự kiện đầu vào là `ALLOC pid size` để xin cấp phát một vùng liên tục
và `FREE pid` để trả lại vùng nhớ.

### Bản đồ bộ nhớ trước và sau khi giải phóng P2

Với [cấu hình mẫu](../input/memory_config.csv), bộ nhớ có 100 KB và ngưỡng
tách là 2 KB. Ba dòng đầu của [tệp sự kiện](../input/events_basic.csv)
lần lượt cấp 10, 20 và 15 KB cho P1, P2 và P3. Mỗi lần chỉ có một hố
để chọn nên cả ba chiến lược cho cùng bản đồ.

```text
Địa chỉ (KB) tăng từ trái sang phải
             0       10              30          45                                          100
             |-------|---------------|-----------|-------------------------------------------|
Sau bước 3   | P1 10 |     P2 20     |   P3 15   |                  FREE 55                  |
             |-------|---------------|-----------|-------------------------------------------|
Sau bước 4   | P1 10 |    FREE 20    |   P3 15   |                  FREE 55                  |
             |-------|---------------|-----------|-------------------------------------------|
```

Mỗi ô ghi mã tiến trình hoặc `FREE` và kích thước tính bằng KB. Đoạn
`[10, 30)` gồm các địa chỉ từ 10 đến 29. Lệnh `FREE P2` ở bước 4 chỉ
thay đổi ô này.

| Thời điểm | `start` (KB) | `size` (KB) | `pid` | `requested_size` (KB) |
|---|---:|---:|---|---:|
| Trước khi giải phóng | 10 | 20 | P2 | 20 |
| Sau khi giải phóng | 10 | 20 | FREE | 0 |

`requested_size` lưu dung lượng tiến trình đã xin. Khi trả bộ nhớ,
trường này về 0 và toàn bộ 20 KB trở thành dung lượng trống. Chỉ tính
phân mảnh nội trên khối đang cấp phát. P3 vẫn chiếm `[30, 45)`, nên hai
hố 20 KB và 55 KB nằm cách nhau. Tổng trống là 75 KB nhưng yêu cầu liên tục
lớn nhất lúc này là 55 KB. Chính hai hố này dẫn đến lựa chọn khác nhau
khi P4 xin 8 KB ở bước 5.

### Giả định của mô hình

Các thuật ngữ dưới đây gồm phân trang (paging), dồn bộ nhớ (compaction) và
quy tắc phân xử khi có nhiều lựa chọn ngang nhau (tie-breaking).

1. Chỉ cấp phát liên tục. Phạm vi bài nộp không bao gồm phân trang hay dồn bộ nhớ.
2. Mỗi `pid` giữ tối đa 1 vùng tại một thời điểm; `ALLOC` với `pid` đang giữ vùng → `ERR_DUP_PID` (kiểm tra trước khi tìm hố), trạng thái không đổi. Sau khi `FREE pid` thành công, `pid` đó có thể được `ALLOC` lại ở bước sau.
3. `FREE` với `pid` chưa tồn tại hoặc đã giải phóng → `ERR_UNKNOWN_PID`, trạng thái không đổi. Khi `FREE` thành công, hố liền kề (trái, phải, hoặc cả hai phía) được **gộp ngay (coalesce)**.
4. Chọn hố: First-Fit = hố đầu tiên theo địa chỉ đủ lớn (`h.size >= size`); Best-Fit = hố nhỏ nhất đủ lớn; Worst-Fit = hố lớn nhất đủ lớn.
5. **Tie-breaking**: nhiều hố cùng kích thước → chọn hố có địa chỉ (`start`) thấp nhất.
6. **Quy tắc cắt hố (split) & `min_split`**: khi tách hố `[start, start + h.size)`, vùng cấp phát luôn lấy phần **địa chỉ thấp** `[start, start + size)` và hố dư nằm ở **địa chỉ cao** `[start + size, start + h.size)`. Nếu phần dư `h.size - size < min_split` (gồm cả trường hợp vừa khít `h.size == size`) thì cấp trọn cả hố, không tạo hố 0 KB; phần dư (`h.size - size`) tính vào **internal fragmentation**.
7. `ALLOC` thất bại (không có hố nào đủ lớn, gồm cả `size > memory_size`) → ghi nhận `FAIL_NO_SPACE`, **không** dừng chương trình; trạng thái không đổi.

### Bất biến trạng thái (Invariants)
Sau mọi thao tác `ALLOC`/`FREE`, danh sách block luôn thỏa:
- Tổng `size` của tất cả block bằng `memory_size` và mọi block có `size > 0`.
- Các block sắp tăng dần theo `start`, liên tiếp, không chồng lấn và không khe hở (`block[i].start + block[i].size == block[i+1].start`).
- Không tồn tại 2 block `FREE` đứng liền kề nhau.

## 2. Mã giả của thuật toán (Q2)

Khi cấp phát, chương trình chọn một hố đủ lớn theo chiến lược đang xét.
Nếu phần dư nhỏ hơn ngưỡng tách, chương trình cấp cả hố. Phần dung lượng
đã cấp vượt quá yêu cầu là phân mảnh nội (internal fragmentation).

Lưu đồ (flowchart) mô tả các nhánh quyết định trong mã giả. Bảng theo dõi
từng bước (trace) ghi lại trạng thái bộ nhớ sau mỗi thao tác để kiểm tra kết quả.

```
ALLOC(pid, size, strategy):
    if exists allocated block with block.pid == pid:
        return ERR_DUP_PID
    candidates = [h for h in free_blocks if h.size >= size]
    if candidates is empty:
        return FAIL_NO_SPACE
    h = first(candidates by start)              if strategy == FIRST
      = argmin(h.size, then h.start)            if strategy == BEST
      = argmax(h.size, then lowest h.start)     if strategy == WORST
    rem = h.size - size
    if rem < min_split:
        # Cấp trọn hố (gồm cả trường hợp vừa khít rem == 0); internal_frag = rem
        replace h with Block(h.start, h.size, pid, requested_size=size)
    else:
        # Tách: vùng cấp phát ở địa chỉ thấp, hố dư ở địa chỉ cao
        replace h with [
            Block(h.start, size, pid, requested_size=size),
            Block(h.start + size, rem, FREE, requested_size=0)
        ]
    return OK

merge(left, right):
    # Hai block FREE liền kề. Giữ block trái và trả về block đã gộp.
    left.size = left.size + right.size
    remove right from block list
    return left

FREE(pid):
    b = find allocated block with block.pid == pid
    if b is None:
        return ERR_UNKNOWN_PID
    b.pid = FREE
    b.requested_size = 0
    if prev(b) exists and prev(b).is_free:
        b = merge(prev(b), b)
    if next(b) exists and next(b).is_free:
        b = merge(b, next(b))
    return OK
```

### Trường hợp biên cần xử lý (Edge cases)
1. **Vượt dung lượng (`size > memory_size`)**: không có hố thỏa `h.size >= size` → trả về `FAIL_NO_SPACE`, trạng thái giữ nguyên.
2. **Xin trọn bộ nhớ (`size == memory_size`)**: chỉ thành công khi toàn bộ bộ nhớ trống (1 hố `[0, memory_size)`) → trả về `OK`, còn 0 hố trống (`free_total = 0`).
3. **Hố vừa khít (`h.size == size`)**: `rem = 0 < min_split` → cấp trọn hố, **không** sinh hố rỗng `size = 0`, `internal_frag = 0`.
4. **Cấp trọn do `min_split` (`0 < h.size - size < min_split`)**: không tách hố, lưu `requested_size = size` để tính `internal_frag = h.size - size`; khi `FREE` block này thì giải phóng toàn bộ `block.size` và xóa phần `internal_frag` tương ứng.
5. **Tie-breaking (nhiều hố bằng nhau)**: Best-Fit và Worst-Fit khi có nhiều hố ứng viên cùng kích thước → luôn chọn hố có `start` nhỏ nhất.
6. **Coalesce đủ 4 tình huống khi `FREE`**:
   - Không gộp (kẹp giữa 2 tiến trình hoặc nằm sát biên `0` / `memory_size` cạnh tiến trình).
   - Chỉ gộp trái (`prev` là `FREE`).
   - Chỉ gộp phải (`next` là `FREE`).
   - Gộp cả 2 phía (`prev` và `next` đều `FREE` → 3 block thành 1 block trống).
     Ví dụ, với `[FREE 10][P1 20][FREE 30]`, `FREE P1` gộp trái thành `[FREE 30][FREE 30]`, rồi gộp phải để còn đúng một hố `(start=0, size=60, FREE, requested_size=0)` (KB).
7. **Lỗi nghiệp vụ giữ nguyên trạng thái**: `ALLOC` trùng `pid` đang giữ vùng (kể cả khi `size` vượt dung lượng → ưu tiên báo `ERR_DUP_PID`); `FREE` `pid` không tồn tại hoặc `FREE` lặp lại 2 lần (`ERR_UNKNOWN_PID`).
8. **Tái sử dụng `pid`**: `ALLOC P1` → `FREE P1` → `ALLOC P1` hợp lệ, cấp vùng nhớ mới bình thường.

(Tuần 2: bổ sung flowchart + trace thủ công cho `events_basic.csv`.)

## 3. Chỉ số đánh giá (Q5)

### Quyết định về phân mảnh nội (Internal Fragmentation)
Đối chiếu với mô hình cấp phát động (Dynamic Partitioning) trong giáo trình *Operating System Concepts* (Silberschatz), nhóm thống nhất **sử dụng cơ chế `min_split`** (thay vì cố định đơn vị cấp phát) để mô phỏng phân mảnh nội:
- Khi cấp phát yêu cầu `size` vào một hố kích thước `h.size`:
  - Nếu `h.size - size < min_split`: cấp luôn toàn bộ hố `h` cho tiến trình (tránh tạo mảnh trống quá nhỏ gây tốn chi phí quản lý). Phần dư `h.size - size` được tính là **Internal Fragmentation** của block đó.
  - Ngược lại (`h.size - size >= min_split`): tách hố thành block đã cấp (`size`, internal frag = `0`) và hố trống mới (`h.size - size`).

| Chỉ số | Ký hiệu / Tên cột | Công thức | Ý nghĩa & Đối chiếu giáo trình |
|--------|-------------------|-----------|--------------------------------|
| Tổng dung lượng trống (Free total) | `free_total` | $\sum_{h \in \text{free blocks}} h.\text{size}$ | Tổng dung lượng bộ nhớ còn trống. |
| Khối trống lớn nhất (Largest free block) | `largest_free` | $\max_{h \in \text{free blocks}} h.\text{size}$ (0 nếu không có hố) | Kích thước vùng trống liên tục lớn nhất có thể cấp phát ngay. |
| Phân mảnh ngoại (External fragmentation) | `external_frag` | $1 - \frac{\text{largest free}}{\text{free total}}$ (0 nếu `free_total = 0`) | Chỉ số định lượng mức độ xé lẻ vùng trống ($0 \le \text{value} < 1$). Theo Silberschatz, *hiện tượng* external fragmentation xảy ra khi `free_total >= size_xin` nhưng `largest_free < size_xin`. |
| Số hố (Hole count) | `hole_count` | $\lvert \text{free blocks} \rvert$ | Tổng số vùng trống rời rạc hiện tại. |
| Phân mảnh nội (Internal fragmentation) | `internal_frag` | $\sum_{b \in \text{allocated blocks}} (b.\text{size} - b.\text{requested size})$ | Tổng phần dư bị lãng phí bên trong các block đã cấp do ngưỡng `min_split`. |
| Tỷ lệ sử dụng (Utilization) | `utilization` | $\frac{\text{used}}{\text{memory size}}$ với $\text{used} = \sum_{b \in \text{allocated blocks}} b.\text{size}$ | Tỷ lệ bộ nhớ đang được sử dụng (gồm cả phần internal frag nằm trong block đã cấp). |
| Số lần cấp phát thất bại (Alloc fail count) | `alloc_fail_count` | Tổng số lệnh `ALLOC` trả về `FAIL_NO_SPACE` | Số lần không thể cấp phát do thiếu vùng trống liên tục đủ lớn. |

### Ví dụ số tính tay (theo `memory_config.csv`: `memory_size = 100`, `min_split = 2`)
Giả sử tại một bước mô phỏng, tổng số lần `ALLOC` thất bại trước đó là `1`, và trạng thái bộ nhớ theo thứ tự địa chỉ gồm 4 block:
1. `[0, 20)`: `P1` — xin `19` KB vào hố `20` KB; vì phần dư `20 - 19 = 1 < min_split (2)` nên cấp cả `20` KB (`internal_frag = 1` KB).
2. `[20, 45)`: `FREE` (`25` KB).
3. `[45, 75)`: `P2` — xin `30` KB, cấp đúng `30` KB (`internal_frag = 0` KB).
4. `[75, 100)`: `FREE` (`25` KB).

Tính tay 7 chỉ số tại bước này:
- **Free total** = `25 + 25 = 50` KB
- **Largest free block** = `max(25, 25) = 25` KB
- **External fragmentation** = `1 - (25 / 50) = 0.50` (50%)
- **Số hố (`hole_count`)** = `2`
- **Internal fragmentation** = `(20 - 19) + (30 - 30) = 1 + 0 = 1` KB
- **Utilization** = `(20 + 30) / 100 = 0.50` (50%)
- **Alloc fail count** = `1`

Độ phức tạp mỗi thao tác với danh sách liên kết: $O(n)$ ($n$ = số block). Cần đo thực nghiệm ở Tuần 6.

## 4. Định dạng CSV

### Cấu hình bộ nhớ

Tệp `input/memory_config.csv` có hai cột `param,value`. Dung lượng bộ nhớ
(`memory_size`) là số nguyên dương, tính bằng KB. Ngưỡng tách hố (`min_split`)
là số nguyên từ 1 trở lên, mặc định là 1 KB.

### Sự kiện đầu vào

Mỗi dòng của `input/events_*.csv` mô tả một sự kiện. Giữ nguyên thứ tự cột `step,op,pid,size`.

| Cột | Ý nghĩa | Điều kiện |
|---|---|---|
| `step` | Số thứ tự bước | Số nguyên tăng dần, bắt đầu từ 1 |
| `op` | Thao tác | `ALLOC` để cấp phát hoặc `FREE` để giải phóng |
| `pid` | Mã tiến trình | Chuỗi không rỗng |
| `size` | Dung lượng yêu cầu, tính bằng KB | Số nguyên dương với `ALLOC`, để trống với `FREE` |

### Kết quả đầu ra

Tệp `output/trace_<strategy>.csv` ghi một dòng cho mỗi bước, theo thứ tự cột sau.

```csv
step,op,pid,size,result,block_start,block_size,free_total,largest_free,hole_count,external_frag,internal_frag
```

Cột `result` ghi kết quả thao tác. Các giá trị gồm `OK` (thành công),
`FAIL_NO_SPACE` (thiếu vùng trống liên tục), `ERR_DUP_PID` (mã tiến trình đã
được cấp phát) và `ERR_UNKNOWN_PID` (không tìm thấy tiến trình để giải phóng).

| Cột kết quả | Ý nghĩa |
|---|---|
| `block_start`, `block_size` | Địa chỉ bắt đầu và kích thước của khối nhớ |
| `free_total`, `largest_free` | Tổng dung lượng trống và kích thước hố lớn nhất |
| `hole_count` | Số hố trống |
| `external_frag`, `internal_frag` | Tỷ lệ phân mảnh ngoại và dung lượng phân mảnh nội |

Tệp `output/summary.csv` tổng hợp các chỉ số cuối cùng của mỗi chiến lược trên một dòng.

## 5. Kiến trúc dự kiến (Q4)

```
src/
  core/   blocks.py  allocator.py  metrics.py     # thuật toán độc lập với giao diện
  io/     csv_reader.py  csv_writer.py            # kiểm tra dữ liệu, báo lỗi theo dòng
  gui/    app.py  memory_map.py  compare_view.py  # Tkinter
tests/    test_allocator.py  test_metrics.py  test_io.py  test_oracle_*.py
```

## 6. Kế hoạch kiểm thử (Q3, Q6)

- **Đối chiếu kết quả.** Tính tay từng bước trong `events_basic.csv` cho cả ba chiến lược.
  So sánh địa chỉ bắt đầu và kích thước khối nhớ dự kiến với `block_start` và `block_size` thực tế.
- **Trường hợp biên.** Thử yêu cầu bằng hoặc lớn hơn tổng bộ nhớ, hố vừa khít và phần dư
  ở hai phía của ngưỡng `min_split`. Kiểm tra cả trường hợp phần dư đúng bằng ngưỡng.
- **Dữ liệu lỗi.** Thử cấp phát trùng mã tiến trình, giải phóng mã chưa tồn tại,
  tệp CSV rỗng và tệp sai cột.
- **Trường hợp dễ nhầm.** Kiểm tra cách Best-Fit và Worst-Fit chọn giữa các hố cùng
  kích thước. Thử gộp hai phía và gộp tại đầu hoặc cuối bộ nhớ.
- **Kiểm thử tải.** Dùng cùng giá trị khởi tạo bộ sinh số ngẫu nhiên để tạo các bộ
  1.000, 10.000 và 100.000 sự kiện. Sau mỗi bước, tổng kích thước các khối phải bằng
  `memory_size`, các khối không chồng lấn và không còn hai hố liền kề.

## 7. Các quyết định kỹ thuật đã chốt

1. **Môi trường.** Dùng Python 3, Tkinter cho ứng dụng trên Windows và pytest
   cho kiểm thử. Giao diện chỉ cung cấp đầu vào và hiển thị kết quả. Khi so sánh,
   mỗi chiến lược bắt đầu với bộ nhớ trống và chạy lại cùng cấu hình, cùng thứ tự sự kiện.
2. **Không dồn bộ nhớ trong phạm vi bài nộp.** Địa chỉ một khối nhớ giữ
   nguyên cho tới khi giải phóng. `FREE` chỉ gộp các hố kề nhau. Nếu còn hai hố
   10 KB và 15 KB bị ngăn bởi một khối đang dùng, yêu cầu 20 KB vẫn trả về
   `FAIL_NO_SPACE` dù tổng dung lượng trống là 25 KB.
3. **Phân mảnh nội (internal fragmentation).** Dùng phân vùng động và ngưỡng
   `min_split`, không làm tròn yêu cầu theo đơn vị cấp phát cố định. Với hố 20 KB
   và ngưỡng 2 KB, xin 19 KB sẽ nhận cả 20 KB và lãng phí 1 KB. Xin 18 KB sẽ
   để lại hố 2 KB vì phần dư bằng ngưỡng. Khi giải phóng, trả lại toàn bộ khối nhớ
   và trừ phần lãng phí của khối đó khỏi tổng phân mảnh nội.
