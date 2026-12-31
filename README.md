# OS_MEM_11 — First-Fit, Best-Fit và Worst-Fit

Bài tập lập trình giải thuật Hệ điều hành — Nhóm 11, đề tài **OS_MEM_11**.

Ứng dụng trên Windows mô phỏng việc cấp phát và thu hồi các vùng nhớ liên tục.
Người dùng có thể xem bản đồ bộ nhớ (memory map) sau từng bước và so sánh
mức phân mảnh nội, phân mảnh ngoại của First-Fit, Best-Fit và Worst-Fit.

> **Tuần 4** · Đang tích hợp ba chiến lược. Xem [tiến độ kiểm thử](docs/progress/week-04.md)
> và [phân công tuần 4](https://github.com/nguyentuio1/OS_MEM_11/milestone/4).
> Các tuần trước gồm [tuần 1](docs/progress/week-01.md), [tuần 2](docs/progress/week-02.md)
> và [tuần 3](docs/progress/week-03.md).

## Cấu trúc kho mã nguồn

```
src/        mã nguồn (core/ thuật toán, gui/ giao diện, io/ đọc và ghi CSV)
tests/      kiểm thử đơn vị, kiểm thử tích hợp và kết quả tính tay để đối chiếu
input/      CSV đầu vào mẫu
output/     tệp CSV ghi kết quả từng bước và bảng tổng hợp
report/     báo cáo (8–12 trang) và hình
docs/       đặc tả, phân công, tiến độ hàng tuần (docs/progress/)
```

## Công nghệ và môi trường

Nhóm dùng **Python 3, Tkinter và pytest**.
Tkinter dùng `Canvas` để vẽ bản đồ bộ nhớ. Lõi thuật toán và các phép tính chỉ số
chạy độc lập với giao diện để có thể kiểm thử bằng pytest.

Từ thư mục gốc của dự án, chạy các lệnh sau trong PowerShell.
Nhóm đã kiểm tra với Python 3.11.9. Các bài kiểm thử chạy độc lập với cửa sổ Tkinter.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Để kiểm tra riêng 10 sự kiện mẫu và trường hợp gộp hố hai phía, chạy

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_week03_integration.py
```

Kiểm tra Python và Tkinter trong PowerShell trước khi làm giao diện.

```powershell
python --version
python -c "import tkinter; print(tkinter.TkVersion)"
```

Nhóm sẽ bổ sung hướng dẫn chạy ứng dụng khi có bản thử nghiệm, dự kiến vào tuần 5.

## Chạy mô phỏng tuần 4

Chạy từ thư mục gốc bằng Python sau khi cài đặt môi trường ở trên.

```python
from src.core.simulation import simulate

events = [
    {"step": 1, "op": "ALLOC", "pid": "P1", "size": 19},
    {"step": 2, "op": "FREE", "pid": "P1", "size": None},
]
steps = simulate(events, memory_size=20, min_split=2)
print(steps[0].metrics["internal_frag"])  # 1 KB
print(steps[1].outcome)  # ("OK", 0, 20)
```

Mỗi bước lưu `event`, `outcome`, `blocks` và `metrics` để truyền vào
`build_step_view`. Dùng số nguyên cho bước và kích thước, dùng `None` khi thu hồi.

Sau khi tích hợp #44, gọi `compare_strategies(events, memory_size=20, min_split=2)`
từ cùng mô-đun. Kết quả có `traces` theo tên chiến lược và `summaries` gồm ba dòng
theo thứ tự `first_fit`, `best_fit`, `worst_fit`. Truyền `summaries` vào
`build_compare_view` khi có #46. Xem các ca còn chờ bằng lệnh sau.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -rs tests/test_week04_integration.py
```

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
| Tính năng, sửa lỗi, tài liệu | `dev` | `feat/5-giao-dien`, `fix/12-chon-ho`, `docs/15-ke-hoach` | `dev` |
| Chuẩn bị bản phát hành | `dev` | `release/<phiên-bản>` | `main` |
| Đồng bộ thay đổi sau phát hành | `main` | `main` | `dev` |

1. Nhận một đầu việc (issue) theo mốc của tuần. Cập nhật `dev` và tạo nhánh riêng, ví dụ cho #5.

   ```bash
   git fetch origin
   git switch dev
   git pull --ff-only origin dev
   git switch -c feat/5-giao-dien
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

Mỗi nhánh công việc gắn với một **issue chính**. Lấy số trên trang Issues của
kho này. Ví dụ, [issue #12](https://github.com/nguyentuio1/OS_MEM_11/issues/12)
là việc lập bảng tính tay. Số PR do GitHub cấp riêng khi mở PR.

| Vị trí | Quy ước | Ví dụ |
|---|---|---|
| Nhánh | `feat/`, `fix/` hoặc `docs/` + số issue + dấu gạch ngang + mô tả ngắn, chữ thường không dấu | `docs/12-luu-do-cap-phat` |
| Commit và tiêu đề PR | `type(scope): mô tả (#số-issue)` hoặc `type: mô tả (#số-issue)` | `docs(core): bổ sung lưu đồ cấp phát (#12)` |
| Mô tả PR hoàn tất đầu việc | Ghi từ khóa đóng ở một dòng riêng để GitHub tự đóng issue khi gộp vào `dev` | `Closes #12` |
| Mô tả PR làm một phần | Ghi tham chiếu ở một dòng riêng và nêu phần còn lại | `Refs #8` |

Giữ tiền tố Conventional Commits bằng tiếng Anh. Viết mô tả và phần giải thích
bằng **tiếng Việt có dấu**, bắt đầu mô tả bằng động từ. Giữ nguyên tên thuật toán,
định danh và tên tệp. Số issue ở cuối tiêu đề commit phải khớp với nhánh và PR.

```bash
git switch -c docs/12-luu-do-cap-phat dev
git add docs/allocator-trace.md
git commit -m "docs(core): bổ sung lưu đồ cấp phát (#12)"
git push -u origin HEAD
```

### Liên kết PR với issue

Trong mô tả PR, ghi thay đổi, cách kiểm tra và một dòng liên kết như ví dụ sau.

```text
Bổ sung lưu đồ ALLOC và FREE cùng bảng tính tay cho ba chiến lược.
Đã kiểm tra tổng kích thước bằng 100 KB sau từng bước của events_basic.csv.

Closes #12
```

- `Fixes #12` và `Resolves #12` cũng có tác dụng đóng như `Closes #12`.
  Chỉ ghi số issue trong tiêu đề commit sẽ tạo tham chiếu và giữ issue mở.
- Với việc chung như #8, mỗi người dùng `Refs #8`. Chỉ đóng việc chung khi đủ các phần.
  Không dùng từ khóa đóng trong commit của PR làm một phần.
- Khi **Squash and merge**, giữ mã issue trong tiêu đề tiếng Việt. GitHub có thể
  thêm số PR phía sau. Giữ các dòng ghi công đồng tác giả. Kiểm tra lại checklist
  và trạng thái issue sau khi gộp.
- Áp dụng từ lúc mở [#27](https://github.com/nguyentuio1/OS_MEM_11/issues/27)
  ngày 18/12/2026. PR mở trước mốc này được giữ tên nhánh. Với PR còn mở, cập nhật
  tiêu đề, mô tả và dùng mã issue cho commit mới. Giữ nguyên lịch sử đã đẩy.
  Commit gộp nhánh, PR phát hành và đồng bộ `main` về `dev` được miễn quy tắc mã issue.

Bot nhắc lỗi quy ước trên PR của thành viên và yêu cầu sửa nếu phát hiện lỗi
nội dung. Trưởng nhóm kiểm tra PR của mình và nhờ thành viên khác duyệt.
