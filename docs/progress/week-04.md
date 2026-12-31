# Tuần 4 — So sánh ba chiến lược cấp phát

## Tiến độ tích hợp

| Thành viên | Công việc | PR |
| --- | --- | --- |
| Nguyên | [#44 Chọn hố](https://github.com/nguyentuio1/OS_MEM_11/issues/44) | Chờ PR |
| Khang | [#45 Bảy chỉ số](https://github.com/nguyentuio1/OS_MEM_11/issues/45) | [#49](https://github.com/nguyentuio1/OS_MEM_11/pull/49) đã gộp |
| Hưng | [#46 Bảng so sánh](https://github.com/nguyentuio1/OS_MEM_11/issues/46) | Chờ PR |
| Nhân | [#47 Đối chiếu độc lập](https://github.com/nguyentuio1/OS_MEM_11/issues/47) | Chờ PR |
| An | [#48 Chạy mô phỏng và tích hợp](https://github.com/nguyentuio1/OS_MEM_11/issues/48) | [Nhánh tích hợp](https://github.com/nguyentuio1/OS_MEM_11/tree/feat/48-tich-hop-ba-chien-luoc) |

## Kết quả trên nhánh tích hợp

Chạy `python -m pytest -q -rs` trong môi trường ảo mới trên Windows với
Python 3.11.9 và pytest 9.2.0, từ nền [dev sau #49](https://github.com/nguyentuio1/OS_MEM_11/commit/bd4c09a38e90d2a0ea0f3f99903201605ea23d6e).

| Đạt | Thất bại | Lỗi | Bỏ qua |
| ---: | ---: | ---: | ---: |
| 54 | 0 | 0 | 2 |

- First-Fit chạy đủ 10 bước với bảy chỉ số. Hai lỗi PID giữ nguyên bộ đếm.
  Hai lần thiếu chỗ trống tăng bộ đếm từ 0 lên 2. Chạy lại cho kết quả giống nhau.
- Ca kiểm tra tách biệt ba lần chạy dùng bộ cấp phát First-Fit thay thế trên
  dữ liệu chỉ có một hố. Ca này kiểm tra việc chuyển tên chiến lược, bản sao và bộ đếm.
- Hai ca đang chờ là `test_all_strategies` (cần #44) và `test_compare_view`
  (cần #44 và #46). Khi các phần này có trên dev, chạy lại và gỡ điều kiện bỏ qua.

## Đối chiếu với bảng tính tay

Trong lần kiểm tra riêng ngoài pytest, nhóm phát lại 30 bản đồ từ
[bảng tính tay](../allocator-trace.md) thay cho bộ cấp phát. Bảy chỉ số ở
từng bước khớp [kết quả dự kiến](../metrics-oracle.md). Vẫn cần chạy
Best-Fit và Worst-Fit thật để xác nhận cách chọn hố.

| Chiến lược | Địa chỉ P4 ở bước 5 (KB) | Trống cuối (KB) | Hố lớn nhất (KB) | Phân mảnh ngoại | Tỷ lệ sử dụng |
| --- | ---: | ---: | ---: | ---: | ---: |
| First-Fit | 10 | 25 | 15 | 0,4000 | 0,7500 |
| Best-Fit | 10 | 25 | 15 | 0,4000 | 0,7500 |
| Worst-Fit | 45 | 25 | 20 | 0,2000 | 0,7500 |

## Trước khi chốt tuần 4

Đối chiếu 30 bản đồ thật với #47, kiểm tra bảng của #46 và cập nhật số ca
trên dev sau khi gộp các PR. Tuần 5 dùng dữ liệu từng bước cho giao diện
Windows, đọc sự kiện từ CSV và xuất nhật ký cùng bảng tổng hợp theo
[đặc tả](../spec.md).
