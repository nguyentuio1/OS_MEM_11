# OS_MEM_11 — First-Fit, Best-Fit và Worst-Fit

Bài tập lập trình giải thuật Hệ điều hành — Nhóm 11, đề tài **OS_MEM_11**.

Ứng dụng trên Windows mô phỏng việc cấp phát và thu hồi các vùng nhớ liên tục.
Người dùng có thể xem bản đồ bộ nhớ (memory map) sau từng bước và so sánh
mức phân mảnh nội, phân mảnh ngoại của First-Fit, Best-Fit và Worst-Fit.

> **Tuần 2** · Nhóm đang hoàn thiện [mô hình và mã giả](docs/spec.md) cùng [kế hoạch kiểm thử](https://github.com/nguyentuio1/OS_MEM_11/issues/15).
> Xem [tiến độ tuần 1](docs/progress/week-01.md) và [công việc tuần 2](https://github.com/nguyentuio1/OS_MEM_11/milestone/2). Chưa có bản chạy được.

## Cấu trúc kho mã nguồn

```
src/        mã nguồn (core/ thuật toán, gui/ giao diện, io/ đọc và ghi CSV)
tests/      kiểm thử đơn vị, kiểm thử tích hợp và kết quả tính tay để đối chiếu
input/      CSV đầu vào mẫu
output/     tệp CSV ghi kết quả từng bước và bảng tổng hợp
report/     báo cáo (8–12 trang) và hình
docs/       đặc tả, phân công, tiến độ hàng tuần (docs/progress/)
```

[Tiến độ tuần 2](docs/progress/week-02.md) ghi kết quả đối chiếu 30 trạng thái bộ nhớ,
các ca kiểm thử dự kiến và phần việc đang chờ duyệt.

## Công nghệ và môi trường

Nhóm dùng **Python 3, Tkinter và pytest**.
Tkinter dùng `Canvas` để vẽ bản đồ bộ nhớ. Lõi thuật toán và các phép tính chỉ số
chạy độc lập với giao diện để có thể kiểm thử bằng pytest.

Kiểm tra Python và Tkinter trong PowerShell trước khi làm giao diện.

```powershell
python --version
python -c "import tkinter; print(tkinter.TkVersion)"
```

Nhóm sẽ bổ sung hướng dẫn chạy ứng dụng khi có bản thử nghiệm, dự kiến vào tuần 5.

## Định dạng CSV

Xem [quy định về các cột dữ liệu](docs/spec.md#4-định-dạng-csv) và hai tệp mẫu
gồm [danh sách sự kiện](input/events_basic.csv) và [cấu hình bộ nhớ](input/memory_config.csv).

## Ngôn ngữ tài liệu

Viết README, tài liệu trong `docs/` và báo cáo bằng **tiếng Việt có dấu**.
Quy ước này áp dụng cho tiêu đề, nội dung, nhãn bảng và chú thích hình.
Khi giới thiệu thuật ngữ chuyên ngành, viết tiếng Việt trước rồi ghi tiếng Anh
trong ngoặc, ví dụ “phân mảnh ngoại (external fragmentation)”.

Giữ nguyên tên thuật toán, tên riêng, nhan đề nguồn trích dẫn, đường dẫn, lệnh,
mã nguồn và tên cột CSV. Ví dụ, dùng “Tổng dung lượng trống” làm nhãn hiển thị
và giữ `free_total` trong tệp CSV.

## Gitflow của nhóm

**`dev` là nhánh mặc định** để tích hợp công việc hằng ngày. **`main` chỉ nhận bản phát hành**.
Cả hai nhánh đều yêu cầu đề nghị gộp thay đổi (pull request, viết tắt là PR)
và ít nhất một người khác phê duyệt.

| Công việc | Tạo nhánh từ | Nhánh làm việc | Đích PR |
|---|---|---|---|
| Tính năng, sửa lỗi, tài liệu | `dev` | `feat/*`, `fix/*`, `docs/*` | `dev` |
| Chuẩn bị bản phát hành | `dev` | `release/<phiên-bản>` | `main` |
| Đồng bộ thay đổi sau phát hành | `main` | `main` | `dev` |

1. Nhận một đầu việc (issue) theo mốc của tuần. Cập nhật `dev` và tạo nhánh riêng, ví dụ cho #5.

   ```bash
   git fetch origin
   git switch dev
   git pull --ff-only origin dev
   git switch -c feat/gui-wireframe
   ```

2. Viết commit theo [quy ước tiếng Việt](#quy-ước-commit-và-tiêu-đề-pr) bên dưới.
   Đẩy nhánh riêng bằng `git push -u origin HEAD`.
3. Mở PR vào **`dev`**, liên kết đến đầu việc, nêu cách kiểm tra và nhờ một bạn rà soát.
   Nếu cần sửa, đẩy commit mới lên cùng nhánh.
4. Cuối tuần, trưởng nhóm cập nhật `docs/progress/week-XX.md` bằng PR vào `dev`.

Khi phát hành, trưởng nhóm tách `release/<phiên-bản>` từ `dev`, chạy kiểm thử và
kiểm tra hướng dẫn cài đặt. Sau khi PR phát hành được duyệt và gộp vào `main`,
gắn thẻ phiên bản trên `main` và mở PR đồng bộ về `dev` nếu có thay đổi.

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
