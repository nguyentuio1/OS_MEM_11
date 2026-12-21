# Tài liệu tham khảo và Khai báo sử dụng AI

## 1. Danh sách nguồn tham khảo (Chuẩn IEEE)

1. **[1]** A. Silberschatz, P. B. Galvin, and G. Gagne, *Operating System Concepts*, 10th ed. Hoboken, NJ, USA: Wiley, 2018, ch. 9 ("Main Memory" — Section 9.2: Contiguous Memory Allocation), pp. 356–359.
   - **Dùng cho phần:** Mô hình phân vùng động (variable partition), cơ chế cấp phát liên tục (First-Fit, Best-Fit, Worst-Fit), khái niệm phân mảnh ngoại vi (external fragmentation), phân mảnh nội (internal fragmentation) và gộp hố trống (coalescing) trong `docs/spec.md` và báo cáo Q1, Q2.

2. **[2]** R. H. Arpaci-Dusseau and A. C. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, v1.10. Arpaci-Dusseau Books, 2023, ch. 17 ("Free-Space Management"), pp. 1–18. [Online]. Available: https://pages.cs.wisc.edu/~remzi/OSTEP/vm-freespace.pdf
   - **Dùng cho phần:** Chiến lược tách hố trống (`splitting` với ngưỡng `min_split`), gộp hố trống liền kề (`coalescing`), quy tắc chọn vùng nhớ (First-Fit, Best-Fit, Worst-Fit), và thiết kế các kịch bản kiểm thử biên/stress test trong `tests/`.

3. **[3]** Bộ môn Hệ điều hành (Operating Systems), *Slide bài giảng Chapter 09 & Chapter 10 (Memory Management)* (`ch9.pptx`, `ch10.pptx`), Tài liệu học tập môn Hệ điều hành, năm học 2025–2026.
   - **Dùng cho phần:** Đối chiếu công thức tính các chỉ số đánh giá hiệu năng (External Fragmentation, Utilization, Largest Free Block) và bài toán trace thủ công (`oracle`) phục vụ kiểm thử đối chiếu ở Tuần 2 và báo cáo Q3, Q5.

4. **[4]** Python Software Foundation, *Python 3 Standard Library Documentation (`csv`)*, 2025. [Online]. Available: https://docs.python.org/3/library/csv.html
   - **Dùng cho phần:** Thiết kế module đọc/ghi và kiểm tra định dạng dữ liệu đầu vào/đầu ra CSV (`src/io/`).

5. **[5]** Holger Krekel et al., *pytest Documentation*, 2025. [Online]. Available: https://docs.pytest.org/
   - **Dùng cho phần:** Thiết lập môi trường kiểm thử tự động và viết unit test/integration test trong thư mục `tests/`.

---

## 2. Khai báo sử dụng AI (AI Usage Declaration)

Phần khai báo hiện tại chỉ ghi nhận công việc do Lưu Thiện Nhân (`Test/Docs`) thực hiện và cách cá nhân kiểm chứng. Bảng này đang được cập nhật; từng thành viên sẽ tự bổ sung công cụ AI đã sử dụng (ví dụ Codex, Gemini, GitHub Copilot), phạm vi công việc của mình và cách kiểm chứng thực tế.

| Tuần | Thành viên | Công cụ AI sử dụng | Mục đích & Phạm vi sử dụng | Cách kiểm chứng của nhóm |
|------|------------|-------------------|----------------------------|--------------------------|
| Tuần 1 | Lưu Thiện Nhân (`Test/Docs`) | Gemini / GitHub Copilot | Hỗ trợ rà soát quy trình Gitflow (nhánh `dev`), chuẩn hóa định dạng trích dẫn IEEE cho `docs/sources.md` và lập khung mẫu khai báo AI. | Đối chiếu lại từng tên sách, tác giả, chương mục với giáo trình gốc (`main_memory.pdf`, `vm-freespace.pdf`) và slide môn học (`ch9.pptx`, `ch10.pptx`); kiểm tra hiển thị Markdown trên GitHub. |
| *(Cập nhật ở các tuần tiếp theo)* | | | | |