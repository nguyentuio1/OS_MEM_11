# Tiến độ Tuần 1

Tuần 1 tập trung vào đề tài, phân vai, đặc tả và cách làm việc trên GitHub.

## Kết quả đến ngày 14/12/2026

- Chọn OS_MEM_11, mô phỏng First-Fit, Best-Fit và Worst-Fit. Đã có [cấu hình bộ nhớ](../../input/memory_config.csv) và [10 sự kiện mẫu](../../input/events_basic.csv).
- [#1](https://github.com/nguyentuio1/OS_MEM_11/issues/1) ghi lại quyết định dùng Python 3, Tkinter, pytest và `min_split`. Phạm vi bài nộp không bao gồm dồn bộ nhớ. Xem [đặc tả, mục 7](../spec.md#7-các-quyết-định-kỹ-thuật-đã-chốt).
- [#2](https://github.com/nguyentuio1/OS_MEM_11/issues/2) đã thiết lập [Gitflow](../../README.md#gitflow-của-nhóm). Nhánh mặc định là `dev`, nhánh phát hành là `main`. Mỗi PR vào hai nhánh này cần ít nhất một lượt duyệt.
- Đã tạo [mốc tuần 2–8](https://github.com/nguyentuio1/OS_MEM_11/milestones) và [bốn đầu việc tuần 2](https://github.com/nguyentuio1/OS_MEM_11/milestone/2).

## Phân công và bằng chứng

| Vai trò | Tuần 1 | Việc tiếp theo |
|---|---|---|
| Trưởng nhóm | [#1](https://github.com/nguyentuio1/OS_MEM_11/issues/1), [#2](https://github.com/nguyentuio1/OS_MEM_11/issues/2) | Kiểm tra tình trạng tham gia của các thành viên và theo dõi các PR vào `dev`. |
| Thuật toán | [#3](https://github.com/nguyentuio1/OS_MEM_11/issues/3), [PR #9](https://github.com/nguyentuio1/OS_MEM_11/pull/9) | Chỉ rõ khối nhớ nào được giữ lại sau khi gộp hố bên trái để xét tiếp hố bên phải. |
| Chỉ số | [#4](https://github.com/nguyentuio1/OS_MEM_11/issues/4), [PR #11](https://github.com/nguyentuio1/OS_MEM_11/pull/11) | Tách phần đăng ký thành viên và giữ công thức, ví dụ trong mục 3. |
| Giao diện | [#5](https://github.com/nguyentuio1/OS_MEM_11/issues/5) | Phác giao diện Tkinter và luồng thao tác với CSV. |
| Kiểm thử và tài liệu | [#6](https://github.com/nguyentuio1/OS_MEM_11/issues/6), [#7](https://github.com/nguyentuio1/OS_MEM_11/issues/7) | Chuẩn bị môi trường pytest, kiểm tra CSV và lập danh mục nguồn. |

Mỗi thành viên cập nhật hàng của mình trong [bảng phân công](../team-plan.md) bằng PR riêng vào `dev` theo [#8](https://github.com/nguyentuio1/OS_MEM_11/issues/8).

## Sử dụng AI

Codex hỗ trợ soạn đặc tả, phân chia công việc, thiết lập quy trình Git và rà soát PR.
Nhóm cần kiểm tra các giả định và tự tính lại ví dụ trước khi dùng làm kết quả đối chiếu.
