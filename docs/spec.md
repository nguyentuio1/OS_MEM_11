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

### Quy tắc chung

- CSV dùng dấu phẩy làm dấu phân cách, mã hóa UTF-8 (có hoặc không có BOM).
  Tên header, thứ tự cột và số cột phải khớp chính xác với schema bên dưới.
- Dòng đầu là header. Một dòng dữ liệu phải có đủ số trường; không được thiếu
  hoặc thừa trường. Bỏ khoảng trắng ở đầu/cuối giá trị trước khi kiểm tra; PID
  sau khi bỏ khoảng trắng phải không rỗng. Dấu phẩy trong giá trị phải được
  đặt trong dấu ngoặc kép theo quy tắc CSV.
- Tệp rỗng, chỉ có header mà không có dữ liệu, header sai và bản ghi rỗng đều
  không hợp lệ. Dòng trắng trong nội dung được báo như một bản ghi lỗi;
  ký tự xuống dòng cuối tệp không tạo thêm bản ghi.
- Khi nạp/kiểm tra tệp, lỗi được báo theo dạng `tên_tệp:dòng: lý do`. Lỗi
  header và tệp rỗng dùng dòng 1; lỗi bản ghi dùng số dòng vật lý trong tệp.
  Lỗi trùng giá trị báo dòng xuất hiện sau; lỗi thiếu dòng/tham số bắt buộc
  báo ở dòng ngay sau dòng cuối của tệp.
  Từ chối toàn bộ tệp, không nạp một phần và không làm đổi dữ liệu/trạng thái
  mô phỏng đang có. Lỗi ghi tệp output được báo kèm đường dẫn; không báo thành
  lỗi một dòng dữ liệu.

### Cấu hình bộ nhớ — `input/memory_config.csv`

Header chính xác là `param,value`. `memory_size` phải xuất hiện đúng một lần;
`min_split` có thể xuất hiện tối đa một lần và mặc định là 1 KB nếu bị bỏ qua.
Thứ tự hai tham số không quan trọng và không chấp nhận tham số khác.

| Cột | Kiểu / đơn vị | Quy tắc |
|---|---|---|
| `param` | Chuỗi định danh | Chỉ nhận `memory_size` hoặc `min_split`; `memory_size` bắt buộc, mỗi giá trị xuất hiện tối đa một lần. |
| `value` | Số nguyên thập phân, KB | Không để trống, không có hậu tố đơn vị. `memory_size` phải lớn hơn 0; `min_split` phải từ 1 trở lên. |

Tệp mẫu có header và hai dòng dữ liệu. Tệp rỗng, thiếu `memory_size`, trùng
tham số, tham số không biết, thiếu/thừa cột hoặc giá trị không phải số nguyên
hợp lệ đều là lỗi định dạng và bị từ chối.

### Sự kiện đầu vào — `input/events_*.csv`

Header chính xác và thứ tự cột là `step,op,pid,size`. Mỗi bản ghi là một sự
kiện; tệp phải có ít nhất một bản ghi.

| Cột | Kiểu / đơn vị | Quy tắc |
|---|---|---|
| `step` | Số nguyên, bước | Bắt đầu từ 1, tăng liên tiếp từng 1 và không lặp. |
| `op` | Chuỗi enum | Chỉ nhận `ALLOC` hoặc `FREE` (phân biệt chữ hoa/thường). |
| `pid` | Chuỗi | Bắt buộc với cả hai thao tác; không rỗng sau khi bỏ khoảng trắng. Giá trị `FREE` được dành riêng để ký hiệu hố trống, không được dùng làm PID và bị từ chối định dạng ở mọi thao tác. |
| `size` | Số nguyên, KB | Bắt buộc và lớn hơn 0 với `ALLOC`; bắt buộc để trống với `FREE`. `0`, số âm và số thập phân không hợp lệ. |

Sai header, thiếu/thừa cột, trường bắt buộc bị trống, kiểu/giá trị không hợp
lệ, `step` không liên tiếp hoặc bản ghi rỗng là lỗi định dạng: từ chối toàn
bộ file và báo tên file, dòng, lý do. Riêng `size > memory_size` vẫn đúng cú
pháp CSV; đây là kết quả mô phỏng `FAIL_NO_SPACE`, không phải lỗi định dạng.

### Trace — `output/trace_<strategy>.csv`

Mỗi chiến lược ghi đúng một dòng cho mỗi sự kiện đã xử lý. Header chính xác:

```csv
step,op,pid,size,result,block_start,block_size,free_total,largest_free,hole_count,external_frag,internal_frag
```

| Cột | Kiểu / đơn vị | Quy tắc và trường để trống |
|---|---|---|
| `step` | Số nguyên, bước | Sao chép số bước đầu vào. |
| `op` | Enum `ALLOC` / `FREE` | Sao chép thao tác đầu vào. |
| `pid` | Chuỗi | Sao chép PID đầu vào. |
| `size` | Số nguyên, KB | Sao chép size; để trống với `FREE`. |
| `result` | Enum | `OK`, `FAIL_NO_SPACE`, `ERR_DUP_PID` hoặc `ERR_UNKNOWN_PID`. |
| `block_start` | Số nguyên, KB | Địa chỉ block bị tác động sau thao tác thành công; để trống nếu thao tác trả mã lỗi. |
| `block_size` | Số nguyên, KB | Kích thước block bị tác động sau thao tác thành công (với `FREE`, sau khi gộp); để trống nếu thao tác trả mã lỗi. |
| `free_total` | Số nguyên, KB | Tổng kích thước các hố sau bước. |
| `largest_free` | Số nguyên, KB | Hố lớn nhất sau bước; bằng 0 nếu không còn hố. |
| `hole_count` | Số nguyên, hố | Số hố sau bước. |
| `external_frag` | Số thực, tỷ lệ lý thuyết `[0,1)` | Snapshot sau bước, xuất với 4 chữ số thập phân; giá trị đã làm tròn trong CSV thuộc `[0,1]` (ví dụ `0.99996` ghi thành `1.0000`); bằng `0.0000` khi `free_total = 0`. |
| `internal_frag` | Số nguyên, KB | Tổng phân mảnh nội sau bước. |

Trace không có cột `utilization` và `alloc_fail_count`; hai chỉ số này được
ghi trong bảng tổng hợp. Dòng trace vẫn được ghi khi thao tác hợp lệ về cú
pháp nhưng thất bại về nghiệp vụ; các chỉ số snapshot phản ánh trạng thái
không đổi sau thao tác đó.

### Bảng tổng hợp — `output/summary.csv`

Header chính xác:

```csv
strategy,free_total,largest_free,external_frag,hole_count,internal_frag,utilization,alloc_fail_count
```

Tệp có đúng ba dòng dữ liệu theo thứ tự `first_fit`, `best_fit`, `worst_fit`;
GUI hiển thị lần lượt là First-Fit, Best-Fit, Worst-Fit.

| Cột | Kiểu / đơn vị | Quy tắc và trường để trống |
|---|---|---|
| `strategy` | Enum | `first_fit`, `best_fit` hoặc `worst_fit`; không để trống. |
| `free_total` | Số nguyên, KB | Giá trị snapshot sau sự kiện cuối. |
| `largest_free` | Số nguyên, KB | Hố lớn nhất; bằng 0 nếu không còn hố. |
| `external_frag` | Số thực, tỷ lệ lý thuyết `[0,1)` | Làm tròn 4 chữ số thập phân; giá trị đã làm tròn trong CSV thuộc `[0,1]` (ví dụ `0.99996` ghi thành `1.0000`); bằng `0.0000` nếu `free_total = 0`. |
| `hole_count` | Số nguyên, hố | Số hố tại trạng thái cuối. |
| `internal_frag` | Số nguyên, KB | Tổng phân mảnh nội tại trạng thái cuối. |
| `utilization` | Số thực, tỷ lệ `[0,1]` | Làm tròn 4 chữ số thập phân. |
| `alloc_fail_count` | Số nguyên, lần | Tổng tích lũy số lệnh `ALLOC` trả `FAIL_NO_SPACE`. |

Không cột nào trong bảng tổng hợp được để trống. Nếu cần đọc/kiểm tra trace
hoặc summary như một CSV, áp dụng cùng quy tắc header, số cột và báo lỗi theo
dòng; output do chương trình sinh ra phải tuân thủ các schema này.

### Lỗi định dạng và lỗi sự kiện

Hai nhóm lỗi không được nhập làm một:

1. **Lỗi định dạng CSV** xảy ra khi đọc file, ví dụ file rỗng, header sai,
   thiếu/thừa cột, giá trị bắt buộc trống, `ALLOC` không có size dương, `FREE`
   lại có size hoặc `step` sai. Không chạy mô phỏng và từ chối toàn bộ file;
   GUI báo tên file, số dòng và lý do.
2. **Lỗi nghiệp vụ của sự kiện** xảy ra khi một dòng đã hợp lệ về cú pháp
   được thực thi: `ERR_DUP_PID`, `ERR_UNKNOWN_PID` hoặc `FAIL_NO_SPACE`
   (bao gồm không có hố liên tục đủ lớn dù tổng dung lượng trống đủ). Đây là
   kết quả hợp lệ của mô phỏng, không từ chối file và luôn được ghi thành dòng
   trace với mã kết quả tương ứng. Trạng thái block không đổi; riêng
   `FAIL_NO_SPACE` tăng `alloc_fail_count`, còn hai mã `ERR_*` không tăng chỉ số
   này. GUI giữ bản đồ, hiện cảnh báo mã lỗi và tiếp tục bước sau.

### Danh sách lỗi input hợp lệ/không hợp lệ cần xử lý

| Trường hợp | Hợp lệ? | Cách xử lý |
|---|---|---|
| Header sự kiện đúng thứ tự `step,op,pid,size`, dòng có đủ 4 trường | Có | Đọc và xử lý sự kiện. |
| Thiếu cột, sai tên/thứ tự header, hoặc dòng thiếu/thừa trường (thừa/thiếu dấu phẩy) | Không | Từ chối toàn bộ tệp, báo lỗi CSV và số dòng; giữ nguyên dữ liệu đã nạp trước đó. |
| `size` của `ALLOC` là số nguyên dương | Có | Xử lý yêu cầu cấp phát. |
| `size` của `ALLOC` âm, bằng 0, không phải số nguyên hoặc không phải số | Không | Từ chối toàn bộ tệp, báo lỗi dữ liệu và số dòng; giữ nguyên dữ liệu đã nạp trước đó. |
| `size` của `FREE` để trống | Có | Xử lý yêu cầu giải phóng. |
| `op` không phải `ALLOC` hoặc `FREE`, hoặc `pid` rỗng | Không | Từ chối toàn bộ tệp, báo lỗi dữ liệu và số dòng; giữ nguyên dữ liệu đã nạp trước đó. |
| `ALLOC` với `pid` đang được cấp phát | CSV hợp lệ, thao tác thất bại | Ghi `ERR_DUP_PID` vào trace, giữ nguyên trạng thái và tiếp tục xử lý các dòng sau. |
| `FREE` với `pid` chưa tồn tại hoặc đã giải phóng | CSV hợp lệ, thao tác thất bại | Ghi `ERR_UNKNOWN_PID` vào trace, giữ nguyên trạng thái và tiếp tục xử lý các dòng sau. |
| Tệp rỗng hoặc chỉ có header, không có sự kiện | Không | Từ chối toàn bộ tệp, báo input không có sự kiện; giữ nguyên dữ liệu đã nạp trước đó. |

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
