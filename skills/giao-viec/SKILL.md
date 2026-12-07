---
name: giao-viec
description: Đề xuất phân công người phụ trách và người duyệt cho Task dựa trên vai trò, năng lực và khối lượng công việc đã khai ở Tab 03; kiểm tra Task chưa có người nhận, quá tải, người không có trong danh sách; chỉ ghi sau khi người quản lý xác nhận và không tự thông báo cho người thực hiện. Dùng khi người dùng gõ /dieu-phoi:giao-viec, nói "giao việc", "ai làm task này", "đề xuất phân công", "task nào chưa có người nhận".
argument-hint: "[Task ID hoặc nhóm]"
---

# /dieu-phoi:giao-viec

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Dữ liệu
`dp.py ds` (Task chưa có người: lọc cột "—"), `dp.py kiem-tra` (mã `CHUA_CO_NGUOI`, `QUA_TAI`, `NGUOI_LA`), Tab 03 (vai trò, năng lực, khối lượng, trạng thái làm việc).
**Danh sách nhân sự rỗng** → không đề xuất tên; nói cần người dùng cung cấp nhân sự (đề xuất thêm vào Tab 03 qua `de-xuat them --tab nhan-su`).

## Bước 2 – Đề xuất
Ghép mỗi Task chưa có người với nhân sự **đã có ở Tab 03** theo: vai trò khớp nhóm công việc; năng lực người dùng đã khai; số Task mở (`Số Task đang phụ trách`) so với khối lượng đã khai; trạng thái làm việc. Mỗi gợi ý ghi **lý do** và nhân sự dự phòng. Không đoán năng lực ngoài những gì đã khai; không chia đều máy móc.
Người duyệt: gợi ý theo vai trò quản lý/trưởng nhóm đã khai; để trống nếu không rõ.
Mỗi Task chỉ **một** người chịu trách nhiệm chính.

## Bước 3 – Trình và chờ xác nhận
Bảng: Task ID | Tên | Đề xuất người phụ trách | Người duyệt | Lý do | Khối lượng sau khi giao.
Quản lý xác nhận (có thể sửa) → tạo đề xuất cho từng Task: `dp.py de-xuat sua --tab task --key RW-03 --set "Người phụ trách=…" --set "Người duyệt=…" --ly-do "Giao việc theo xác nhận"` → `dp.py duyet … --trich "<nguyên văn>"`.
Sau khi ghi: soạn **nội dung bàn giao** cho từng người (Task, đầu ra, deadline, tiêu chí) để người dùng tự gửi — **Agent không tự gửi** thông báo.
`dp.py ghi-phien`.
