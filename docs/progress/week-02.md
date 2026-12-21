# Tuần 2 — Mô hình bộ nhớ và kế hoạch kiểm thử

**Đối chiếu mô hình ngày 18/12/2026.** Cả 30 bản đồ tính tay khớp với phép mô phỏng
độc lập. Bước 5 là lần đầu vị trí cấp phát khác nhau. Nhóm chưa có bản chạy
của lõi để ghi kết quả kiểm thử thực tế.

## Phân công và bằng chứng

| Thành viên | Đầu việc | Kết quả tại thời điểm đối chiếu |
|---|---|---|
| An | [#26](https://github.com/nguyentuio1/OS_MEM_11/issues/26) · Mô hình và tích hợp | [PR #29](https://github.com/nguyentuio1/OS_MEM_11/pull/29) bổ sung sơ đồ, bảng đối chiếu và tiến độ. Chờ duyệt. |
| Nguyên | [#12](https://github.com/nguyentuio1/OS_MEM_11/issues/12) · Lưu đồ và bảng tính tay | [PR #24](https://github.com/nguyentuio1/OS_MEM_11/pull/24) có 2 lưu đồ và 30 trạng thái. Chờ duyệt. |
| Khang | [#13](https://github.com/nguyentuio1/OS_MEM_11/issues/13) · Bảy chỉ số | [PR #25](https://github.com/nguyentuio1/OS_MEM_11/pull/25) có kết quả mẫu và ca biên. Chờ duyệt. |
| Hưng | [#14](https://github.com/nguyentuio1/OS_MEM_11/issues/14) · Thiết kế giao diện | Đã gộp [PR #22](https://github.com/nguyentuio1/OS_MEM_11/pull/22) vào `dev`. |
| Nhân | [#15](https://github.com/nguyentuio1/OS_MEM_11/issues/15) · Định dạng CSV và kế hoạch kiểm thử | [PR #32](https://github.com/nguyentuio1/OS_MEM_11/pull/32) có đặc tả CSV và 11 ca kiểm thử. Đã rà soát bản `479b523`, chờ duyệt. |

## Đối chiếu ba chiến lược

Dùng [cấu hình](../../input/memory_config.csv) 100 KB, `min_split = 2` KB và
[10 sự kiện](../../input/events_basic.csv). Mỗi chiến lược bắt đầu từ bộ nhớ trống.
Để kiểm tra độc lập, mô phỏng 100 ô, mỗi ô 1 KB. Sau từng sự kiện, gom các ô
liền nhau có cùng mã để lấy địa chỉ đầu, kích thước và chủ sở hữu. So sánh từng
bộ ba này với [bảng thuật toán](https://github.com/nguyentuio1/OS_MEM_11/blob/1ce6c1d469f8d0abfa55a3e45d4f05b66fa4d6c1/docs/allocator-trace.md)
và [bảng chỉ số](https://github.com/nguyentuio1/OS_MEM_11/blob/5a98fe2344e460883badf97f532eb3504d63f9f5/docs/metrics-oracle.md).

| Bước | Chiến lược | Các hố theo địa chỉ (KB) | Tổng trống (KB) | Hố lớn nhất (KB) | Phân mảnh ngoại | Tỷ lệ sử dụng |
|---:|---|---|---:|---:|---:|---:|
| 4 | Cả ba | 20, 55 | 75 | 55 | 26,67% | 25% |
| 5 | First-Fit và Best-Fit | 12, 55 | 67 | 55 | 17,91% | 33% |
| 5 | Worst-Fit | 20, 47 | 67 | 47 | 29,85% | 33% |
| 10 | First-Fit và Best-Fit | 10, 15 | 25 | 15 | 40,00% | 75% |
| 10 | Worst-Fit | 20, 5 | 25 | 20 | 20,00% | 75% |

Ở cả năm dòng, số hố là **2**, phân mảnh nội **0 KB** và số lần cấp phát
thất bại tích lũy **0**. Phân mảnh ngoại bằng `1 − hố lớn nhất / tổng trống`.
Ví dụ, sau bước 5 của Worst-Fit, `1 − 47/67 ≈ 29,85%`.

- **Bước 4.** P3 ngăn hai hố gộp lại như [sơ đồ trong đặc tả](../spec.md#bản-đồ-bộ-nhớ-trước-và-sau-khi-giải-phóng-p2).
  Bản đồ và bảy chỉ số khớp với mục 5.2 của [thiết kế giao diện](../gui-wireframe.md).
- **Bước 5.** P4 xin 8 KB. Hố 20 KB ở địa chỉ 10 vừa là hố đủ lớn đầu tiên
  vừa là hố nhỏ nhất đủ lớn. First-Fit và Best-Fit cấp đoạn `[10, 18)`.
  Worst-Fit chọn hố lớn nhất 55 KB và cấp `[45, 53)`. Đây là mốc đối chiếu
  cho giao diện khi chạy từng bước. Bản phác thảo chỉ minh họa bước 4 và bước 10.
- **Bước 10.** Bảng so sánh và ba bản đồ ở mục 3.4 của thiết kế giao diện
  khớp với kết quả cuối. Nếu thử thêm một yêu cầu 20 KB, chỉ Worst-Fit
  đáp ứng được trên bộ dữ liệu này. Yêu cầu giả định nằm ngoài 10 sự kiện.

### Mã giả và lưu đồ

Lưu đồ trong PR #24 khớp với [mã giả](../spec.md#2-mã-giả-của-thuật-toán-q2).
`ALLOC` kiểm tra trùng PID trước khi chọn hố. Nếu nhiều hố cùng kích thước
được chọn, ưu tiên địa chỉ thấp. Dư 1 KB thì cấp trọn hố, dư đúng 2 KB thì tách.
`FREE` đặt lại `requested_size`, gộp bên trái rồi xét bên phải từ khối vừa gộp.
Ở Worst-Fit, bước 6 gộp với hố bên phải thành 30 KB, bước 9 gộp với hố
bên trái thành 45 KB. Ca gộp cả hai bên cần dữ liệu riêng.

Cả 30 thao tác đều trả về `OK`. Sau mỗi bước, các khối có kích thước dương,
phủ kín `[0, 100)` theo thứ tự, không chồng lấn và không có hai hố liền nhau.

## Rà soát yêu cầu kiểm thử

Đã đối chiếu [kế hoạch của Nhân](https://github.com/nguyentuio1/OS_MEM_11/blob/479b5230c8b61a256bf831bb47d6211e9aafbb65/docs/test-plan.md) với mô hình.
Cả 11 ca đều có đầu vào, kết quả mong đợi, cột thực tế để trống và trạng thái **Chưa chạy**.

| Nhóm ca | Kết quả rà soát |
|---|---|
| Q3-01 đến Q3-03 | Khớp bản đồ First-Fit ở bước 10. Phần dư đúng 2 KB tạo hố mới. Hai hố bằng nhau tại 0 và 30 thì chọn 0. |
| CORE-04 đến CORE-07 | Khi trả P2, gộp hai phía thành hố 40 KB. Trùng PID và trả PID lạ giữ nguyên bản đồ. Hai hố 15 KB không cấp được khối 20 KB. |
| E2E-08 và E2E-09 | Từ chối toàn bộ tệp rỗng hoặc sai định dạng. Giá trị `FREE` dành riêng cho hố trống nên không thể dùng làm PID. |
| E2E-10 | Đối chiếu địa chỉ P4 ở bước 5 và kết quả cuối ở bước 10 với bảng trên. Nhật ký có 12 cột và bảng tổng hợp có 8 cột. |
| E2E-11 | Chuỗi 5 lệnh cho kết quả `OK → ERR_DUP_PID → ERR_UNKNOWN_PID → FAIL_NO_SPACE → OK`. Cuối cùng còn một hố 100 KB và đúng một lần thiếu chỗ. |

[Đặc tả CSV ở PR #32](https://github.com/nguyentuio1/OS_MEM_11/blob/479b5230c8b61a256bf831bb47d6211e9aafbb65/docs/spec.md#4-định-dạng-csv)
quy định để trống kích thước yêu cầu khi giải phóng và hai trường địa chỉ, kích thước khối khi gặp lỗi sự kiện.
Tỷ lệ phân mảnh ngoại có thể làm tròn thành `1.0000` trong CSV. Kế hoạch thử tải dùng hạt giống 42,
ba cỡ 1.000, 10.000 và 100.000 sự kiện, đo riêng phần lõi và lấy trung vị 5 lượt.

### Tám ví dụ đối chiếu của trưởng nhóm

Các ví dụ dưới đây bổ sung cho 11 ca của #15. Mỗi dòng bắt đầu
từ 100 KB trống, trừ khi ghi rõ bước có sẵn. Dùng First-Fit nếu không nêu chiến lược.
**Tất cả đều chưa chạy trên ứng dụng.** Để trống cột kết quả thực tế trong kế hoạch
cho đến khi có bản chạy.

| Ca | Đầu vào | Kết quả mong đợi |
|---|---|---|
| Thông thường | Bốn dòng đầu của tệp sự kiện mẫu | Sau `FREE P2`, hai hố tại 10 và 45, tổng trống 75 KB. |
| Ngưỡng tách | Xin 98 KB, sau đó xin 2 KB | Lần đầu để lại hố 2 KB. Lần sau vừa khít, không còn hố, phân mảnh ngoại bằng 0. |
| Phân mảnh nội | Xin 99 KB rồi giải phóng | Cấp 100 KB, phân mảnh nội 1 KB. Sau khi trả, phân mảnh nội về 0. |
| Hai hố bằng nhau | Cấp A 20, B 60 rồi trả A. Xin C 10 KB | Cả ba chiến lược chọn địa chỉ 0 thay vì 80. |
| Gộp hai phía | Cấp A 10, B 20 rồi trả A, trả B | Trước khi trả B có hai hố 10 và 70 KB. Cuối cùng chỉ còn một hố 100 KB tại 0. |
| PID lỗi | Cấp A 10, xin lại A 101 rồi trả X | `ERR_DUP_PID`, tiếp theo `ERR_UNKNOWN_PID`. Giữ nguyên bản đồ và số lần thiếu chỗ. |
| Thiếu vùng liên tục | Sau bước 4, xin 60 KB | `FAIL_NO_SPACE` dù còn 75 KB. Giữ bản đồ, tăng số lần thất bại lên 1. |
| CSV không hợp lệ | Tệp rỗng, thiếu cột hoặc dòng 2 có `ALLOC` thiếu kích thước | Từ chối nạp, chỉ rõ tệp và vị trí lỗi nếu có. Giữ trạng thái trước khi nạp. |

## Việc còn lại và tuần 3

1. Duyệt và gộp các PR còn mở vào `dev`. Kiểm tra lại mục 4 khi ghép [PR #31](https://github.com/nguyentuio1/OS_MEM_11/pull/31) và PR #32 vì cả hai đều mô tả lỗi CSV.
2. Test mẫu ở PR #31 đã chạy đạt với pytest. Đây mới là kiểm tra môi trường. [PR #30](https://github.com/nguyentuio1/OS_MEM_11/pull/30) có danh mục nguồn và phần khai báo AI của Nhân. Mỗi thành viên cần bổ sung phần mình đã kiểm chứng.
3. Tuần 3 bắt đầu lập trình lõi cấp phát và hàm tính chỉ số. Dùng các bảng đã duyệt
   để viết kiểm thử đơn vị. Kiểm tra luồng đọc CSV, mô phỏng và xuất kết quả khi đủ các mô-đun.

Codex hỗ trợ dựng sơ đồ, kiểm tra các trạng thái theo từng KB và tổng hợp tiến độ.
