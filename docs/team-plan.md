# Phân công nhóm 11 — OS_MEM_11

Nhóm 5 người. Điền tên/MSSV/GitHub vào bảng, rồi giao việc theo vai.

| # | Vai trò | Họ tên | MSSV | GitHub |
|---|---------|--------|------|--------|
| 1 | Trưởng nhóm / quản lý tiến độ / tích hợp | Trịnh Bình An | 079207039266 | [@nguyentuio1](https://github.com/nguyentuio1) |
| 2 | Thuật toán lõi (allocator) | Trần Nguyễn | 079207050355 | @nguyent790355-lang |
| 3 | Chỉ số, so sánh & hiệu năng |Trần Đức Khang |060207009336 |@tranduckhangne-design |
| 4 | GUI & trực quan hóa | | | |
| 5 | Dữ liệu CSV, kiểm thử & tài liệu | Lưu Thiện Nhân | 080207000697 | nhanthienluu01012000-lab |

## Trách nhiệm theo vai

**1. Trưởng nhóm** — tạo repo/milestone/issue, duyệt PR, viết `docs/progress/week-XX.md`, chốt đặc tả,
ghép các module, phụ trách phần "Quản lý nhóm & đóng góp" của báo cáo, nhắc deadline.

**2. Thuật toán lõi** — `src/core/`: mô hình block (start, size, pid|free), `allocate()` với First/Best/Worst-Fit,
`free()` + gộp (coalesce) hố liền kề, tie-breaking, lỗi (không đủ chỗ, pid trùng, free pid không tồn tại).
Viết pseudocode/flowchart cho Q2. Core **không import GUI**.

**3. Chỉ số & hiệu năng** — `src/core/metrics.py`: external fragmentation, largest free block, số hố, utilization,
số lần alloc thất bại, internal fragmentation (nếu dùng min_split/đơn vị cấp phát), so sánh 3 chiến lược
trên cùng bộ sự kiện; benchmark & stress test (N sự kiện tăng dần), phân tích độ phức tạp (Q5).

**4. GUI** — `src/gui/`: nhập/chọn CSV, chọn chiến lược, chạy từng bước / chạy hết, vẽ memory map theo từng bước,
bảng chỉ số, màn hình so sánh 3 chiến lược, nút xuất CSV. Không để logic thuật toán trong GUI.

**5. Dữ liệu & kiểm thử** — `src/io/` đọc/kiểm tra/ghi CSV (báo lỗi rõ dòng nào sai), `tests/` (pytest):
oracle tính tay độc lập GUI, test thường/biên/dễ sai, input rỗng/không hợp lệ, expected-vs-actual;
README, bảng nguồn tham khảo (≥4), khai báo AI, khung báo cáo.

## Review chéo (đề xuất)

| Người viết | Người review |
|-----------|--------------|
| 2 (core) | 5 (test) |
| 3 (metrics) | 2 |
| 4 (GUI) | 1 |
| 5 (io/test) | 3 |
| 1 (tích hợp/docs) | 4 |

## Lộ trình 8 tuần

| Tuần | Mục tiêu | Phụ trách chính |
|------|----------|-----------------|
| 1 | Chốt đặc tả, phân vai, repo, issue/milestone | 1 (cả nhóm đọc spec) |
| 2 | Mô hình + pseudocode + test plan + định nghĩa CSV | 2, 5 |
| 3–4 | Lõi thuật toán + metrics + unit test | 2, 3, 5 |
| 5 | GUI, đọc/ghi CSV, memory map | 4, 5 |
| 6 | Kiểm thử đúng đắn + stress/performance | 3, 5 |
| 7 | Hoàn thiện, review chéo, sửa lỗi, dọn repo | tất cả |
| 8 | Báo cáo, video demo công khai, bảo vệ | 1 + tất cả |

## Checklist Tuần 1 (theo đề bài)

- [x] Chọn đề tài: OS_MEM_11 (First/Best/Worst-Fit)
- [ ] Mỗi người điền thông tin vào bảng trên và được thêm làm collaborator
- [ ] Chốt ngôn ngữ + thư viện GUI (đề xuất: Python + Tkinter + pytest)
- [ ] Đọc xong `docs/spec.md`, góp ý/chốt giả định
- [ ] Tạo milestone Tuần 2–8 và issue cho Tuần 2
- [ ] Đọc slide Chapter 03 (contiguous allocation) + giáo trình, ghi nguồn
