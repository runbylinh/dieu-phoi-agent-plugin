---
name: phan-ra-cong-viec
description: Module 02 – Phân rã Task: chuyển từng hoạt động đã duyệt thành Task có thể giao và kiểm tra (Task ID, tên, mô tả, nhóm, đầu vào, đầu ra, tiêu chí hoàn thành, deadline, priority, dependency, link tài liệu), xác định thứ tự triển khai, phát hiện Task trùng, thiếu đầu ra, chưa có người nhận, ghi vào Tab 02 sau khi duyệt. Dùng khi người dùng gõ /dieu-phoi:phan-ra-cong-viec, nói "phân rã task", "chia hoạt động thành đầu việc", "lập task list".
argument-hint: "[Activity ID hoặc tất cả]"
---

# /dieu-phoi:phan-ra-cong-viec

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Đầu vào
`dp.py ds` và `dp.py timeline`: hoạt động nào đã duyệt (Tab 01), hoạt động nào đã có Task. Chưa có hoạt động → chạy `/dieu-phoi:lap-ke-hoach` trước.

## Bước 2 – Phân rã
Mỗi hoạt động → Task **cụ thể, giao được, kiểm được**:
- Task ID (`<DỰ ÁN>-NN`, liên tục), Task Name động từ + đối tượng, Mô tả, Nhóm công việc.
- **Đầu vào cần có**, **Output**, **Completion Criteria** (kiểm chứng được: "có link …", "được … ký duyệt").
- **Dependency**: Task phải xong trước (ghi Task ID; chỉ phụ thuộc thật, không nối tràn lan).
- Priority (Cao/Trung bình/Thấp) theo ảnh hưởng đến mục tiêu và các Task phía sau.
- Start/Deadline: chỉ điền khi có mốc từ người dùng/timeline; **không tự đặt** — thiếu thì để trống và hỏi.
- Người phụ trách/Người duyệt: để trống ở bước này (giao ở `/dieu-phoi:giao-viec`) trừ khi người dùng đã chỉ định.
Task không phải của Agent này làm (viết content, lập media plan…) vẫn là Task — đầu ra là sản phẩm của Agent chuyên môn.

## Bước 3 – Tự kiểm tra (trước khi trình)
Lập file CSV nháp (cột đúng tên Tab 02) trong `nhap/`, hoặc dùng `de-xuat them` từng Task. Sau đó chạy `dp.py kiem-tra` trên bản đã duyệt; trước khi duyệt tự rà: trùng tên, thiếu đầu ra/tiêu chí, vòng phụ thuộc, deadline Task vượt thời hạn hoạt động.

## Bước 4 – Trình và ghi
Trình hai bảng: **A. Execution Plan theo hoạt động**, **B. Task List chi tiết**, kèm danh sách chỗ trống (người, deadline).
`dp.py nhap-ke-hoach --tab task --file nhap/task-list.csv --ly-do "Phân rã <hoạt động>"` → đề xuất PD-xxxx.
Quản lý duyệt → `dp.py duyet`. Script chặn: thiếu Output/Completion Criteria, Dependency không tồn tại, vòng phụ thuộc, người không có ở Tab 03.
Duyệt xong: `dp.py kiem-tra`, `dp.py ghi-phien`. Bước tiếp: `/dieu-phoi:giao-viec`.
