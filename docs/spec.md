# Đặc tả OS_MEM_11 — Tuần 1

## 1. Bài toán và mô hình (Q1)

Mỗi tiến trình có mã `pid` và có thể yêu cầu một vùng nhớ liên tục. Một khối nhớ
(block) chưa cấp phát được gọi là hố trống. Mỗi bước mô phỏng xử lý một sự kiện,
sau đó ghi lại các khối đang sử dụng và các hố còn trống.

Bộ nhớ chính là **một dải liên tục** `[0, memory_size)` đơn vị (KB), chia động (variable partition).
Trạng thái = danh sách block sắp theo địa chỉ, mỗi block `(start, size, pid | FREE)`.

Hai sự kiện đầu vào là `ALLOC pid size` để xin cấp phát một vùng liên tục
và `FREE pid` để trả lại vùng nhớ.

### Giả định của mô hình

Các thuật ngữ dưới đây gồm phân trang (paging), dồn bộ nhớ (compaction) và
quy tắc phân xử khi có nhiều lựa chọn ngang nhau (tie-breaking).

1. Chỉ có cấp phát liên tục, không paging, không compaction (compaction để mở rộng nếu còn thời gian).
2. Mỗi pid giữ tối đa 1 vùng tại một thời điểm; `ALLOC` pid đang giữ vùng → lỗi.
3. Khi `FREE`, hố liền kề được **gộp (coalesce)**.
4. Chọn hố: First-Fit = hố đầu tiên theo địa chỉ đủ lớn; Best-Fit = hố nhỏ nhất đủ lớn; Worst-Fit = hố lớn nhất.
5. **Tie-breaking**: nhiều hố cùng kích thước → chọn hố có địa chỉ thấp nhất.
6. Phần dư sau khi cắt: nếu `dư < min_split` thì cấp luôn cả hố (phần dư thành **internal fragmentation**); ngược lại tách hố mới.
7. `ALLOC` thất bại (không hố nào đủ) → ghi nhận `FAIL`, **không** dừng chương trình; trạng thái không đổi.

## 2. Mã giả của thuật toán (Q2)

Khi cấp phát, chương trình chọn một hố đủ lớn theo chiến lược đang xét.
Nếu phần dư nhỏ hơn ngưỡng tách, chương trình cấp cả hố. Phần dung lượng
đã cấp vượt quá yêu cầu là phân mảnh nội (internal fragmentation).

Lưu đồ (flowchart) mô tả các nhánh quyết định trong mã giả. Bảng theo dõi
từng bước (trace) ghi lại trạng thái bộ nhớ sau mỗi thao tác để kiểm tra kết quả.

```
ALLOC(pid, size, strategy):
    candidates = [h for h in free_blocks if h.size >= size]
    if empty: return FAIL
    h = first(candidates by address)        if strategy == FIRST
      = argmin(size, then address)          if strategy == BEST
      = argmax(size, then lowest address)   if strategy == WORST
    if h.size - size < min_split: allocate whole h   # internal frag = h.size - size
    else: split h -> [allocated(size)] + [free(h.size - size)]
FREE(pid):
    mark block free; merge with free neighbours (prev/next)
```
(Tuần 2: bổ sung flowchart + trace thủ công cho `events_basic.csv`.)

## 3. Chỉ số đánh giá (Q5)

Một yêu cầu chỉ được cấp phát khi có ít nhất một hố đủ lớn. Chỉ số phân mảnh
ngoại (external fragmentation) cho biết tỷ lệ dung lượng trống nằm ngoài hố lớn nhất.

| Chỉ số | Cách tính |
|---|---|
| Tổng dung lượng trống | Cộng kích thước của tất cả các hố. |
| Kích thước hố lớn nhất | Lấy kích thước lớn nhất trong các hố, hoặc 0 khi không còn hố. |
| Phân mảnh ngoại | `1 - largest_free / free_total`. Quy ước bằng 0 khi `free_total = 0`. |
| Số hố | Đếm các vùng trống liên tục trong bộ nhớ. |
| Phân mảnh nội | Cộng phần chênh lệch giữa kích thước thực cấp và kích thước yêu cầu của từng khối đang dùng. |
| Tỷ lệ sử dụng bộ nhớ | Chia tổng dung lượng đã cấp cho `memory_size`. |
| Số lần cấp phát thất bại | Đếm các lệnh `ALLOC` trả về `FAIL_NO_SPACE`. |

Với danh sách liên kết gồm `n` khối nhớ, mỗi thao tác có độ phức tạp O(n).
Nhóm sẽ đo thời gian thực hiện ở tuần 6.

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
