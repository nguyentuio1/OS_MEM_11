# Cấp phát và giải phóng bộ nhớ liên tục

Theo [đặc tả](spec.md), mỗi chiến lược chạy lại từ một hố trống 100 KB
với `min_split = 2` KB trong [memory_config.csv](../input/memory_config.csv).
Cả ba dùng cùng 10 sự kiện trong [events_basic.csv](../input/events_basic.csv).

**Bước 5 là lần đầu bản đồ bộ nhớ khác nhau.** P4 xin 8 KB. First-Fit và
Best-Fit chọn hố 20 KB tại 10, còn Worst-Fit chọn hố 55 KB tại 45.
Nếu chỉ so cột `result`, cả 30 thao tác đều trả về `OK`.

## 1. Lưu đồ

### ALLOC

```mermaid
flowchart TD
    A(["ALLOC(pid, size)"]) --> B{"PID đang giữ bộ nhớ?"}
    B -->|Có| D["ERR_DUP_PID"]
    B -->|Không| C{"Có hố đủ lớn?"}
    C -->|Không| E["FAIL_NO_SPACE"]
    C -->|Có| S{"Chiến lược"}
    S -->|First-Fit| F["Hố đủ lớn đầu tiên theo địa chỉ"]
    S -->|Best-Fit| G["Hố nhỏ nhất đủ lớn"]
    S -->|Worst-Fit| H["Hố lớn nhất"]
    F --> R["Dư = kích thước hố - size"]
    G --> R
    H --> R
    R --> T{"Dư nhỏ hơn min_split?"}
    T -->|Có| U["Cấp cả hố cho PID"]
    T -->|Không| V["Cấp size KB ở đầu hố, giữ hố dư ở cuối"]
    U --> W["Ghi requested_size = size"]
    V --> W
    W --> K(["OK"])
```

Khi nhiều hố cùng kích thước được chọn, lấy hố có `start` nhỏ nhất.
First-Fit luôn duyệt theo địa chỉ tăng dần. Với ngưỡng 2 KB, dư 0 hoặc 1 KB
thì cấp cả hố, dư đúng 2 KB thì tách. Phần dư khi cấp cả hố là phân mảnh nội.

### FREE

```mermaid
flowchart TD
    A(["FREE(pid)"]) --> B{"Tìm thấy khối b của PID?"}
    B -->|Không| E["ERR_UNKNOWN_PID"]
    B -->|Có| C["Đặt b.pid = FREE và b.requested_size = 0"]
    C --> L{"Khối liền trái tồn tại và trống?"}
    L -->|Có| M["b = merge(prev(b), b)"]
    L -->|Không| R{"Khối liền phải của b tồn tại và trống?"}
    M --> R
    R -->|Có| N["b = merge(b, next(b))"]
    R -->|Không| K(["OK"])
    N --> K
```

`merge` cộng kích thước hai hố, xóa hố phải và trả về hố trái.
Sau khi gộp trái, dùng chính hố vừa nhận để xét bên phải. Mọi thao tác
trả về lỗi đều giữ nguyên bản đồ bộ nhớ.

## 2. Bảng tính tay

Mỗi khối ghi theo thứ tự `(start, size, PID hoặc FREE)`, từ địa chỉ thấp
đến cao. Chẳng hạn `(10,8,P4)` chiếm đoạn `[10,18)` tính bằng KB.
Trước bước 1, bản đồ là `(0,100,FREE)`. Cột cuối cộng dung lượng đã cấp
và dung lượng trống sau thao tác.

### First-Fit

Ở bước 7, hố 10 KB tại 0 quá nhỏ. Hố kế tiếp tại 18 vừa đủ 12 KB cho P5.

| Bước | Sự kiện | Kết quả | Bản đồ sau bước | Đã cấp + trống (KB) |
|---:|---|---|---|---:|
| 1 | `ALLOC P1 10` | `OK` | `(0,10,P1)` `(10,90,FREE)` | 10 + 90 = 100 |
| 2 | `ALLOC P2 20` | `OK` | `(0,10,P1)` `(10,20,P2)` `(30,70,FREE)` | 30 + 70 = 100 |
| 3 | `ALLOC P3 15` | `OK` | `(0,10,P1)` `(10,20,P2)` `(30,15,P3)` `(45,55,FREE)` | 45 + 55 = 100 |
| 4 | `FREE P2` | `OK` | `(0,10,P1)` `(10,20,FREE)` `(30,15,P3)` `(45,55,FREE)` | 25 + 75 = 100 |
| 5 | `ALLOC P4 8` | `OK` | `(0,10,P1)` `(10,8,P4)` `(18,12,FREE)` `(30,15,P3)` `(45,55,FREE)` | 33 + 67 = 100 |
| 6 | `FREE P1` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,FREE)` `(30,15,P3)` `(45,55,FREE)` | 23 + 77 = 100 |
| 7 | `ALLOC P5 12` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,P3)` `(45,55,FREE)` | 35 + 65 = 100 |
| 8 | `ALLOC P6 30` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,P3)` `(45,30,P6)` `(75,25,FREE)` | 65 + 35 = 100 |
| 9 | `FREE P3` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,FREE)` `(45,30,P6)` `(75,25,FREE)` | 50 + 50 = 100 |
| 10 | `ALLOC P7 25` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,FREE)` `(45,30,P6)` `(75,25,P7)` | 75 + 25 = 100 |

### Best-Fit

Các hố nhỏ nhất đủ lớn cũng là các hố đủ lớn đầu tiên trong bộ dữ liệu này. Vì vậy cả 10 bản đồ trùng với First-Fit.

| Bước | Sự kiện | Kết quả | Bản đồ sau bước | Đã cấp + trống (KB) |
|---:|---|---|---|---:|
| 1 | `ALLOC P1 10` | `OK` | `(0,10,P1)` `(10,90,FREE)` | 10 + 90 = 100 |
| 2 | `ALLOC P2 20` | `OK` | `(0,10,P1)` `(10,20,P2)` `(30,70,FREE)` | 30 + 70 = 100 |
| 3 | `ALLOC P3 15` | `OK` | `(0,10,P1)` `(10,20,P2)` `(30,15,P3)` `(45,55,FREE)` | 45 + 55 = 100 |
| 4 | `FREE P2` | `OK` | `(0,10,P1)` `(10,20,FREE)` `(30,15,P3)` `(45,55,FREE)` | 25 + 75 = 100 |
| 5 | `ALLOC P4 8` | `OK` | `(0,10,P1)` `(10,8,P4)` `(18,12,FREE)` `(30,15,P3)` `(45,55,FREE)` | 33 + 67 = 100 |
| 6 | `FREE P1` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,FREE)` `(30,15,P3)` `(45,55,FREE)` | 23 + 77 = 100 |
| 7 | `ALLOC P5 12` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,P3)` `(45,55,FREE)` | 35 + 65 = 100 |
| 8 | `ALLOC P6 30` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,P3)` `(45,30,P6)` `(75,25,FREE)` | 65 + 35 = 100 |
| 9 | `FREE P3` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,FREE)` `(45,30,P6)` `(75,25,FREE)` | 50 + 50 = 100 |
| 10 | `ALLOC P7 25` | `OK` | `(0,10,FREE)` `(10,8,P4)` `(18,12,P5)` `(30,15,FREE)` `(45,30,P6)` `(75,25,P7)` | 75 + 25 = 100 |

### Worst-Fit

Ở bước 8, cả hai hố đều đủ cho P6. Worst-Fit chọn hố 35 KB tại 65 dù hố 30 KB tại 0 vừa khít.

| Bước | Sự kiện | Kết quả | Bản đồ sau bước | Đã cấp + trống (KB) |
|---:|---|---|---|---:|
| 1 | `ALLOC P1 10` | `OK` | `(0,10,P1)` `(10,90,FREE)` | 10 + 90 = 100 |
| 2 | `ALLOC P2 20` | `OK` | `(0,10,P1)` `(10,20,P2)` `(30,70,FREE)` | 30 + 70 = 100 |
| 3 | `ALLOC P3 15` | `OK` | `(0,10,P1)` `(10,20,P2)` `(30,15,P3)` `(45,55,FREE)` | 45 + 55 = 100 |
| 4 | `FREE P2` | `OK` | `(0,10,P1)` `(10,20,FREE)` `(30,15,P3)` `(45,55,FREE)` | 25 + 75 = 100 |
| 5 | `ALLOC P4 8` | `OK` | `(0,10,P1)` `(10,20,FREE)` `(30,15,P3)` `(45,8,P4)` `(53,47,FREE)` | 33 + 67 = 100 |
| 6 | `FREE P1` | `OK` | `(0,30,FREE)` `(30,15,P3)` `(45,8,P4)` `(53,47,FREE)` | 23 + 77 = 100 |
| 7 | `ALLOC P5 12` | `OK` | `(0,30,FREE)` `(30,15,P3)` `(45,8,P4)` `(53,12,P5)` `(65,35,FREE)` | 35 + 65 = 100 |
| 8 | `ALLOC P6 30` | `OK` | `(0,30,FREE)` `(30,15,P3)` `(45,8,P4)` `(53,12,P5)` `(65,30,P6)` `(95,5,FREE)` | 65 + 35 = 100 |
| 9 | `FREE P3` | `OK` | `(0,45,FREE)` `(45,8,P4)` `(53,12,P5)` `(65,30,P6)` `(95,5,FREE)` | 50 + 50 = 100 |
| 10 | `ALLOC P7 25` | `OK` | `(0,25,P7)` `(25,20,FREE)` `(45,8,P4)` `(53,12,P5)` `(65,30,P6)` `(95,5,FREE)` | 75 + 25 = 100 |

## 3. Kiểm tra kết quả

- **Gộp hố ở bước 6 và 9.** Với Worst-Fit, trả P1 tạo hố từ 0 có
  kích thước `10 + 20 = 30` KB. Trả P3 mở rộng hố này thành `30 + 15 = 45` KB.
  Với First-Fit và Best-Fit, P4 ngăn việc gộp ở bước 6, còn P5 và P6 nằm
  hai bên P3 ở bước 9.
- **Sau bước 10**, mỗi chiến lược còn 25 KB trống. First-Fit và Best-Fit
  còn hai hố 10 và 15 KB. Worst-Fit còn hai hố 20 và 5 KB. Nếu xin thêm
  18 KB ngay lúc này, chỉ Worst-Fit đáp ứng được. Yêu cầu này nằm ngoài 10 bước.
- **Cả 30 bản đồ** đều bắt đầu tại 0, kết thúc tại 100, có tổng kích thước
  100 KB. Mỗi khối có kích thước dương và kết thúc đúng nơi khối tiếp theo
  bắt đầu. Không có hai khối `FREE` liền nhau. Không bước nào dư 1 KB khi
  cấp phát nên phân mảnh nội luôn bằng 0 KB.
