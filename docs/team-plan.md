# Phân công nhóm 11 — OS_MEM_11

Nhóm có 5 thành viên. Mỗi người cập nhật hàng của mình bằng một PR riêng vào `dev`.

| # | Vai trò | Họ tên | MSSV | GitHub |
|---|---------|--------|------|--------|
| 1 | Trưởng nhóm / quản lý tiến độ / tích hợp | Trịnh Bình An | 079207039266 | [@nguyentuio1](https://github.com/nguyentuio1) |
| 2 | Thuật toán lõi (allocator) | Trần Nguyễn | 079207050355 | @nguyent790355-lang |
| 3 | Chỉ số, so sánh & hiệu năng |Trần Đức Khang |060207009336 |@tranduckhangne-design |
| 4 | GUI & trực quan hóa | Nguyễn Duy Hưng | 079207028088 | hungndemail-collab |
| 5 | Dữ liệu CSV, kiểm thử & tài liệu | Lưu Thiện Nhân | 080207000697 | nhanthienluu01012000-lab |

## Trách nhiệm theo vai

**1. Trưởng nhóm** quản lý kho mã nguồn, đặt mốc tiến độ, phân công và duyệt PR vào `dev`.
Trưởng nhóm chốt đặc tả, tích hợp các mô-đun, nhắc hạn và cập nhật `docs/progress/week-XX.md`
mỗi tuần. Trong báo cáo, trưởng nhóm tổng hợp cách quản lý và đóng góp của từng thành viên.

**2. Thuật toán lõi** xây dựng mô hình khối nhớ trong `src/core/`. Hàm `allocate()` chọn hố
theo First-Fit, Best-Fit hoặc Worst-Fit. Hàm `free()` giải phóng vùng nhớ và gộp các hố
liền kề. Phần này xử lý trường hợp nhiều hố bằng nhau, thiếu chỗ, trùng mã tiến trình
hoặc giải phóng mã không tồn tại. Viết mã giả và lưu đồ cho Q2. Lõi chạy độc lập với giao diện.

**3. Chỉ số và hiệu năng** tính tổng dung lượng trống, kích thước hố lớn nhất, số hố,
tỷ lệ sử dụng bộ nhớ, số lần cấp phát thất bại và mức phân mảnh nội, ngoại trong
`src/core/metrics.py`. So sánh ba chiến lược trên cùng bộ sự kiện, tăng dần số sự kiện
để đo hiệu năng và kiểm thử tải, rồi phân tích độ phức tạp cho Q5.

**4. Giao diện đồ họa (GUI)** xây dựng các màn hình trong `src/gui/`. Người dùng chọn
tệp CSV và chiến lược, chạy từng bước hoặc toàn bộ, xem bản đồ bộ nhớ, so sánh chỉ số
giữa ba chiến lược và xuất kết quả. Giao diện lấy kết quả từ lõi thuật toán.

**5. Dữ liệu, kiểm thử và tài liệu** đọc, kiểm tra và ghi CSV trong `src/io/`, báo rõ
dòng có lỗi. Viết các ca kiểm thử bằng pytest trong `tests/` và đối chiếu kết quả thực tế
với kết quả tính tay. Bao phủ trường hợp thông thường, trường hợp biên, lỗi dễ bỏ sót
và dữ liệu rỗng hoặc sai định dạng. Chuẩn bị README, ít nhất bốn nguồn tham khảo,
khai báo sử dụng AI và khung báo cáo.

## Đề xuất rà soát chéo

| Người viết | Người rà soát |
|-----------|--------------|
| 2. Thuật toán | 5. Kiểm thử |
| 3. Chỉ số | 2. Thuật toán |
| 4. Giao diện | 1. Trưởng nhóm |
| 5. Dữ liệu và kiểm thử | 3. Chỉ số |
| 1. Tích hợp và tài liệu | 4. Giao diện |

## Lộ trình 8 tuần

| Tuần | Mục tiêu | Phụ trách chính |
|------|----------|-----------------|
| 1 | Chốt đặc tả, phân vai, lập kho mã nguồn và các mốc công việc | 1 và cả nhóm |
| 2 | Xây dựng mô hình, mã giả, kế hoạch kiểm thử và quy định về CSV | 2, 5 |
| 3–4 | Lập trình lõi, tính các chỉ số và kiểm thử đơn vị | 2, 3, 5 |
| 5 | Làm giao diện, đọc và ghi CSV, vẽ bản đồ bộ nhớ | 4, 5 |
| 6 | Kiểm tra tính đúng đắn, kiểm thử tải và đo hiệu năng | 3, 5 |
| 7 | Rà soát chéo, sửa lỗi và sắp xếp kho mã nguồn | Cả nhóm |
| 8 | Nộp báo cáo, công bố video minh họa và bảo vệ | Cả nhóm |

## Danh sách công việc tuần 1

- [x] Chọn đề tài OS_MEM_11 (First-Fit, Best-Fit và Worst-Fit)
- [ ] Mỗi người điền thông tin vào bảng trên và nhận lời mời cộng tác
- [x] Chốt Python 3, Tkinter và pytest theo [đặc tả](spec.md#7-các-quyết-định-kỹ-thuật-đã-chốt)
- [ ] Đọc `docs/spec.md`, góp ý và thống nhất các giả định
- [x] Tạo các mốc tuần 2–8 và [đầu việc tuần 2](https://github.com/nguyentuio1/OS_MEM_11/milestone/2)
- [ ] Đọc bài giảng chương 3 về cấp phát liên tục và giáo trình, ghi lại nguồn
