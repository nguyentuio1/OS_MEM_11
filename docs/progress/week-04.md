# Tuần 4 — So sánh ba chiến lược cấp phát

## Tiến độ tích hợp

| Thành viên | Công việc | PR |
| --- | --- | --- |
| Nguyễn | [#44 Chọn hố](https://github.com/nguyentuio1/OS_MEM_11/issues/44) | [#52](https://github.com/nguyentuio1/OS_MEM_11/pull/52) đã gộp |
| Khang | [#45 Bảy chỉ số](https://github.com/nguyentuio1/OS_MEM_11/issues/45) | [#49](https://github.com/nguyentuio1/OS_MEM_11/pull/49) đã gộp |
| Hưng | [#46 Bảng so sánh](https://github.com/nguyentuio1/OS_MEM_11/issues/46) | [#51](https://github.com/nguyentuio1/OS_MEM_11/pull/51) đã gộp |
| Nhân | [#47 Đối chiếu độc lập](https://github.com/nguyentuio1/OS_MEM_11/issues/47) | Chờ PR |
| An | [#48 Chạy mô phỏng và tích hợp](https://github.com/nguyentuio1/OS_MEM_11/issues/48) | [#50](https://github.com/nguyentuio1/OS_MEM_11/pull/50) đang tích hợp |

## Kết quả trên nhánh tích hợp

Sau khi đồng bộ `dev` tại `b758b22`, chạy `python -m pytest -q -rs` trên Windows
với Python 3.11.9. Cả 80 ca đều đạt, không có lỗi hoặc ca bị bỏ qua.

- Cả ba chiến lược chạy từ bộ nhớ trống với cùng 10 sự kiện. Các lần chạy
  độc lập, không dùng chung bản đồ hay bộ đếm thất bại.
- Hai lỗi PID giữ nguyên bộ đếm. Hai lần thiếu chỗ tăng bộ đếm từ 0 lên 2.
- Bảng so sánh giữ nguyên số gốc và hiển thị hai tỷ lệ với bốn chữ số thập phân.

## Đối chiếu với bảng tính tay

Đã so địa chỉ, kích thước và PID của từng khối do bộ cấp phát thật trả về
với [bảng tính tay](../allocator-trace.md) trong một lần kiểm tra riêng.
Cả 30 bản đồ đều khớp. Kiểm thử tích hợp kiểm tra bảy chỉ số sau từng bước
theo [bảng chỉ số](../metrics-oracle.md).

| Chiến lược | Địa chỉ P4 ở bước 5 (KB) | Trống cuối (KB) | Hố lớn nhất (KB) | Phân mảnh ngoại | Tỷ lệ sử dụng |
| --- | ---: | ---: | ---: | ---: | ---: |
| First-Fit | 10 | 25 | 15 | 0,4000 | 0,7500 |
| Best-Fit | 10 | 25 | 15 | 0,4000 | 0,7500 |
| Worst-Fit | 45 | 25 | 20 | 0,2000 | 0,7500 |

## Trước khi chốt tuần 4

Tích hợp bộ kiểm thử độc lập của Nhân ở #47 và cập nhật số ca
trên dev sau khi gộp các PR. Tuần 5 dùng dữ liệu từng bước cho giao diện
Windows, đọc sự kiện từ CSV và xuất nhật ký cùng bảng tổng hợp theo
[đặc tả](../spec.md).
