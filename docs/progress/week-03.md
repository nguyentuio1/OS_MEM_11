# Tuần 3 — Tích hợp First-Fit

## Kết quả chạy mẫu

Với [cấu hình](../../input/memory_config.csv) 100 KB và ngưỡng tách 2 KB,
cả 10 [sự kiện](../../input/events_basic.csv) đều trả `OK`.
Sau mỗi thao tác, bộ kiểm thử kiểm tra bất biến trên bản sao các khối,
tính chỉ số và tạo dữ liệu hiển thị mà không mở cửa sổ Tkinter.

| Bước | Thao tác | Vùng được đánh dấu | Tổng trống |
| --- | --- | --- | --- |
| 4 | Thu hồi P2 | Hố 20 KB tại 10 KB | 75 KB |
| 5 | Cấp 8 KB cho P4 | P4 tại 10 KB | 67 KB |
| 10 | Cấp 25 KB cho P7 | P7 tại 75 KB | 25 KB |

Cuối bước 10 còn hai hố ở địa chỉ 0 KB và 30 KB, kích thước lần lượt
10 KB và 15 KB. Phân mảnh nội bằng 0 KB. Xem [bảng tính tay](../allocator-trace.md).

Ca riêng dùng 60 KB để kiểm tra thu hồi giữa hai hố. Sau khi giải phóng P2,
`free()` trả `("OK", 0, 40)`. Bản đồ đánh dấu cả hố 40 KB vừa gộp.
Bản sao trước khi thu hồi vẫn còn P2.

## Cách kiểm tra lại

Làm theo [hướng dẫn cài đặt](../../README.md#công-nghệ-và-môi-trường).
Kết quả trong môi trường ảo mới trên Windows với Python 3.11.9 và pytest 9.2.0
khi chạy `python -m pytest -q` từ thư mục gốc của từng phiên bản.

| Phiên bản | Đạt | Thất bại | Lỗi | Bỏ qua |
| --- | ---: | ---: | ---: | ---: |
| [dev sau ba PR](https://github.com/nguyentuio1/OS_MEM_11/commit/e5ece39eb4d2e9ca62f65d9f33fdd65348e1891a) | 25 | 0 | 0 | 0 |
| Thêm [hai ca tích hợp](../../tests/test_week03_integration.py) | 27 | 0 | 0 | 0 |

Các số trên chỉ tính những ca pytest đã thu thập. Bộ kiểm thử của Nhân
chưa có trong lần chạy này. Các ca cần cửa sổ giao diện cũng chưa chạy.

## Bàn giao

| Thành viên | Công việc | PR |
| --- | --- | --- |
| Nguyên | [#33 Cấp phát và thu hồi](https://github.com/nguyentuio1/OS_MEM_11/issues/33) | [#38](https://github.com/nguyentuio1/OS_MEM_11/pull/38) |
| Khang | [#34 Bất biến và chỉ số](https://github.com/nguyentuio1/OS_MEM_11/issues/34) | [#40](https://github.com/nguyentuio1/OS_MEM_11/pull/40) |
| Hưng | [#35 Dữ liệu hiển thị](https://github.com/nguyentuio1/OS_MEM_11/issues/35) | [#39](https://github.com/nguyentuio1/OS_MEM_11/pull/39) |
| Nhân | [#36 Kiểm thử lõi và đối chiếu từng khối](https://github.com/nguyentuio1/OS_MEM_11/issues/36) | Chờ PR |
| An | [#37 Tích hợp và ghi kết quả](https://github.com/nguyentuio1/OS_MEM_11/issues/37) | [PR của An](https://github.com/nguyentuio1/OS_MEM_11/pulls?q=is%3Apr+head%3Afeat%2F37-tich-hop-first-fit) |

Sau khi gộp phần của Nhân vào `dev`, chạy lại toàn bộ bộ kiểm thử,
cập nhật kết quả và liên kết PR trước khi đóng #37.

## Tuần 4

Bổ sung Best-Fit và Worst-Fit, tính tỷ lệ phân mảnh ngoại, tỷ lệ sử dụng
và số lần cấp phát thất bại. Dùng cùng dữ liệu mẫu để đối chiếu ba chiến lược.
