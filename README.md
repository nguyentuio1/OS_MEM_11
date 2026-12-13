# OS_MEM_11 — First-Fit, Best-Fit và Worst-Fit

Bài tập lập trình giải thuật Hệ điều hành — Nhóm 11, đề tài **OS_MEM_11**.

Ứng dụng desktop (GUI) mô phỏng cấp phát/thu hồi vùng nhớ liên tục theo ba chiến lược
First-Fit, Best-Fit, Worst-Fit; hiển thị memory map, internal/external fragmentation và so sánh chiến lược.

> Trạng thái: **Tuần 1 — đặc tả & dựng repo**. Chưa có code. Xem [docs/spec.md](docs/spec.md) và [docs/team-plan.md](docs/team-plan.md).

## Cấu trúc repo

```
src/        mã nguồn (core/ thuật toán, gui/ giao diện, io/ đọc-ghi CSV)
tests/      unit/integration test, oracle tính tay
input/      CSV đầu vào mẫu
output/     CSV trace/kết quả do chương trình sinh ra
report/     báo cáo (8–12 trang) và hình
docs/       đặc tả, phân công, tiến độ hàng tuần (docs/progress/)
```

## Cài đặt & chạy

_Sẽ cập nhật khi có bản chạy được (dự kiến Tuần 5)._

## Định dạng CSV

Xem [docs/spec.md](docs/spec.md#4-định-dạng-csv). Ví dụ: [input/events_basic.csv](input/events_basic.csv), [input/memory_config.csv](input/memory_config.csv).

## Quy ước làm việc

- Nhánh `main` luôn chạy được. Mỗi việc làm trên nhánh `feat/<tên-việc>`, gộp qua Pull Request, **ít nhất 1 người khác review**.
- Commit theo Conventional Commits: `feat(core): add best-fit`, `test(core): add tie case`, `docs: ...`.
- Mỗi đầu việc là một GitHub Issue (template `Task`), gắn vào milestone theo tuần.
- Cuối mỗi tuần trưởng nhóm cập nhật `docs/progress/week-XX.md` (bằng chứng tiến độ).
