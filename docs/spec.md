# Đặc tả OS_MEM_11 (bản nháp Tuần 1 — cần cả nhóm chốt)

## 1. Bài toán và mô hình (Q1)

Bộ nhớ chính là **một dải liên tục** `[0, memory_size)` đơn vị (KB), chia động (variable partition).
Trạng thái = danh sách block sắp theo địa chỉ, mỗi block `(start, size, pid | FREE)`.

Sự kiện đầu vào: `ALLOC pid size` (xin cấp phát một vùng liên tục) và `FREE pid` (trả vùng nhớ).

### Giả định (đề xuất)
1. Chỉ có cấp phát liên tục, không paging, không compaction (compaction để mở rộng nếu còn thời gian).
2. Mỗi pid giữ tối đa 1 vùng tại một thời điểm; `ALLOC` pid đang giữ vùng → lỗi.
3. Khi `FREE`, hố liền kề được **gộp (coalesce)**.
4. Chọn hố: First-Fit = hố đầu tiên theo địa chỉ đủ lớn; Best-Fit = hố nhỏ nhất đủ lớn; Worst-Fit = hố lớn nhất.
5. **Tie-breaking**: nhiều hố cùng kích thước → chọn hố có địa chỉ thấp nhất.
6. Phần dư sau khi cắt: nếu `dư < min_split` thì cấp luôn cả hố (phần dư thành **internal fragmentation**); ngược lại tách hố mới.
7. `ALLOC` thất bại (không hố nào đủ) → ghi nhận `FAIL`, **không** dừng chương trình; trạng thái không đổi.

## 2. Giải thuật (Q2) — pseudocode sơ bộ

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

## 3. Chỉ số (Q5)

| Chỉ số | Công thức |
|--------|-----------|
| Free total | Σ size các hố |
| Largest free block | max size hố |
| External fragmentation | `1 - largest_free / free_total` (0 nếu free_total = 0) |
| Số hố | |free_blocks| |
| Internal fragmentation | Σ (block_cấp_phát − size_xin) |
| Utilization | `used / memory_size` |
| Alloc fail count | số ALLOC bị FAIL |

Độ phức tạp mỗi thao tác với danh sách liên kết: O(n) (n = số block). Cần đo thực nghiệm ở Tuần 6.

## 4. Định dạng CSV

**`input/memory_config.csv`** — `param,value`: `memory_size` (int > 0), `min_split` (int ≥ 1, mặc định 1).

**`input/events_*.csv`** — cột: `step,op,pid,size`
- `step` số nguyên tăng dần từ 1; `op` ∈ {`ALLOC`,`FREE`}; `pid` chuỗi không rỗng; `size` bắt buộc với ALLOC (int > 0), để trống với FREE.

**`output/trace_<strategy>.csv`** (chương trình sinh) — mỗi bước một dòng:
`step,op,pid,size,result,block_start,block_size,free_total,largest_free,hole_count,external_frag,internal_frag`
với `result` ∈ {`OK`,`FAIL_NO_SPACE`,`ERR_DUP_PID`,`ERR_UNKNOWN_PID`}.

**`output/summary.csv`** — một dòng mỗi chiến lược với chỉ số cuối cùng.

## 5. Kiến trúc dự kiến (Q4)

```
src/
  core/   blocks.py  allocator.py  metrics.py     # thuần logic, không phụ thuộc GUI
  io/     csv_reader.py  csv_writer.py            # kiểm tra dữ liệu, báo lỗi theo dòng
  gui/    app.py  memory_map.py  compare_view.py  # Tkinter
tests/    test_allocator.py  test_metrics.py  test_io.py  test_oracle_*.py
```

## 6. Kiểm thử (Q3, Q6) — kế hoạch sơ bộ
- Oracle tính tay cho `events_basic.csv` × 3 chiến lược (bảng expected: block_start/size sau mỗi bước).
- Biên: size = memory_size; size > memory_size; size = hố vừa khít; `min_split`; free rồi gộp 2 phía; FREE pid chưa có; ALLOC trùng pid; CSV rỗng/sai cột.
- Test dễ sai: tie Best-Fit/Worst-Fit nhiều hố bằng nhau; gộp hố ở đầu/cuối bộ nhớ.
- Stress: sinh ngẫu nhiên có seed cố định 1e3 / 1e4 / 1e5 sự kiện; so khớp bất biến (tổng size = memory_size, không chồng lấn, không hai hố liền kề chưa gộp).

## 7. Câu hỏi mở cho nhóm
1. Ngôn ngữ/GUI: Python + Tkinter (đề xuất) hay C#/Java?
2. Có làm compaction không?
3. Đơn vị cấp phát cố định (để có internal fragmentation "thật") hay chỉ dùng `min_split`?
