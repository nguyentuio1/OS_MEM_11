# OS_MEM_11 — First-Fit, Best-Fit và Worst-Fit

Bài tập lập trình giải thuật Hệ điều hành — Nhóm 11, đề tài **OS_MEM_11**.

Ứng dụng desktop (GUI) mô phỏng cấp phát/thu hồi vùng nhớ liên tục theo ba chiến lược
First-Fit, Best-Fit, Worst-Fit; hiển thị memory map, internal/external fragmentation và so sánh chiến lược.

> **Tuần 1** · Nhóm đang hoàn thiện [đặc tả](docs/spec.md) và [phân công](docs/team-plan.md).
> Theo dõi [tiến độ tuần 1](docs/progress/week-01.md). Chưa có bản chạy được.

## Cấu trúc repo

```
src/        mã nguồn (core/ thuật toán, gui/ giao diện, io/ đọc-ghi CSV)
tests/      unit/integration test, oracle tính tay
input/      CSV đầu vào mẫu
output/     CSV trace/kết quả do chương trình sinh ra
report/     báo cáo (8–12 trang) và hình
docs/       đặc tả, phân công, tiến độ hàng tuần (docs/progress/)
```

## Công nghệ và môi trường

Nhóm chốt **Python 3, Tkinter và pytest**. Ứng dụng desktop chạy trên Windows.
Tkinter dùng `Canvas` để vẽ bản đồ bộ nhớ. Lõi thuật toán và các phép tính chỉ số
chạy độc lập với giao diện để có thể kiểm thử bằng pytest.

Kiểm tra Python và Tkinter trong PowerShell trước khi làm giao diện.

```powershell
python --version
python -c "import tkinter; print(tkinter.TkVersion)"
```

_Sẽ cập nhật khi có bản chạy được (dự kiến Tuần 5)._

## Định dạng CSV

Xem [docs/spec.md](docs/spec.md#4-định-dạng-csv). Ví dụ: [input/events_basic.csv](input/events_basic.csv), [input/memory_config.csv](input/memory_config.csv).

## Gitflow của nhóm

**`dev` là nhánh mặc định** để tích hợp công việc hằng ngày. **`main` chỉ nhận bản phát hành**.
Cả hai nhánh đều yêu cầu pull request (PR) và ít nhất một người khác phê duyệt.

| Công việc | Tạo nhánh từ | Nhánh làm việc | Đích PR |
|---|---|---|---|
| Tính năng, sửa lỗi, tài liệu | `dev` | `feat/*`, `fix/*`, `docs/*` | `dev` |
| Chuẩn bị bản phát hành | `dev` | `release/<phiên-bản>` | `main` |
| Đồng bộ thay đổi sau phát hành | `main` | `main` | `dev` |

1. Nhận issue trong milestone của tuần. Cập nhật `dev` và tạo nhánh riêng, ví dụ cho #5.

   ```bash
   git fetch origin
   git switch dev
   git pull --ff-only origin dev
   git switch -c feat/gui-wireframe
   ```

2. Viết commit theo [quy ước tiếng Việt](#quy-ước-commit-và-tiêu-đề-pr) bên dưới.
   Đẩy nhánh riêng bằng `git push -u origin HEAD`.
3. Mở PR vào **`dev`**, liên kết issue, nêu cách kiểm tra và nhờ một bạn review.
   Nếu cần sửa, đẩy commit mới lên cùng nhánh.
4. Cuối tuần, trưởng nhóm cập nhật `docs/progress/week-XX.md` bằng PR vào `dev`.

Khi phát hành, trưởng nhóm tách `release/<phiên-bản>` từ `dev`, chạy kiểm thử và
kiểm tra hướng dẫn cài đặt. Sau khi PR phát hành được duyệt và gộp vào `main`,
gắn tag phiên bản trên `main` và mở PR đồng bộ về `dev` nếu có thay đổi.

## Quy ước commit và tiêu đề PR

Giữ tiền tố Conventional Commits `type(scope):` hoặc `type:`. Viết phần mô tả
và nội dung giải thích bằng **tiếng Việt có dấu**. Bắt đầu mô tả bằng động từ
và nêu rõ thay đổi. Giữ nguyên tên thuật toán, định danh trong mã và tên tệp.

```text
feat(core): thêm thuật toán First-Fit
fix(core): gộp hai hố liền kề sau khi giải phóng bộ nhớ
test(metrics): kiểm tra phân mảnh nội khi phần dư bằng ngưỡng
docs(gui): phác thảo màn hình bản đồ bộ nhớ
```

Khi dùng **Squash and merge** vào `dev`, GitHub lấy tiêu đề PR làm tiêu đề
commit. Trước khi gộp, kiểm tra lại tiếng Việt và giữ các dòng ghi công đồng tác giả.
Với commit đã đẩy trước khi áp dụng quy ước, chỉ cần chuẩn hóa tiêu đề PR.
