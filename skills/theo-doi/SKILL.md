---
name: theo-doi
description: Module 03 – Theo dõi và quản lý Task: xem tiến độ, lọc theo nhân sự/chiến dịch/nhóm/trạng thái, cập nhật trạng thái Task (Chưa làm, Đang làm, Chờ duyệt, Bị chặn, Hoàn thành, Tạm dừng) qua duyệt, phân biệt hoàn thành và đã được duyệt, không đánh dấu hoàn thành khi chưa có đầu ra kiểm chứng, lưu lịch sử cập nhật, ghi bảng Tiến độ (Tab 04). Dùng khi người dùng gõ /dieu-phoi:theo-doi, nói "cập nhật task", "task X đang làm", "tiến độ thế nào", "xem việc của An".
argument-hint: "[Task ID hoặc bộ lọc]"
---

# /dieu-phoi:theo-doi

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Xem
- Tổng quan: `dp.py tien-do --ghi` (ghi Tab 04, tính lại số Task mở ở Tab 03).
- Lọc: `dp.py ds --nguoi "<tên>"` · `--chien-dich <ID>` · `--nhom "<nhóm>"` · `--trang-thai "Bị chặn"`.
- Kiểm tra dữ liệu: `dp.py kiem-tra`. Lịch sử: `dp.py lich-su`.

## Cập nhật trạng thái (người báo → Agent đề xuất → duyệt)
Người dùng nói "Task X chuyển sang …" → tạo đề xuất, không ghi thẳng:
`dp.py de-xuat sua --tab task --key X --set "Status=…" [--set "Link tài liệu=…"] [--set "Lý do bị chặn=…"] --ly-do "<ai báo, lúc nào>"`.
Rồi xin xác nhận theo giao thức (quy-tac.md mục 4) và `dp.py duyet`.

Luật chuyển trạng thái (script thực thi):
| Sang | Điều kiện |
| --- | --- |
| Đang làm | Task phụ thuộc chưa có đầu ra → vẫn được nhưng có cảnh báo |
| Chờ duyệt | Từ Đang làm/Bị chặn; **bắt buộc có Link tài liệu** (đầu ra để người duyệt kiểm) |
| Bị chặn | **Bắt buộc ghi Lý do bị chặn** (thiếu đầu vào/quyết định nào) |
| Hoàn thành | Chỉ từ Chờ duyệt; có Link đầu ra; mọi Dependency đã Hoàn thành; `--nguoi-duyet` phải **đúng Người duyệt của Task** |
| Tạm dừng | Có quyết định dừng/hoãn; Task phía sau bị nêu ảnh hưởng |
**Hoàn thành ≠ người làm báo "xong".** Người làm báo xong → Chờ duyệt (kèm link). Người duyệt xác nhận → Hoàn thành; script ghi "Xác nhận bởi" + ngày.
Script từ chối → đọc lý do, nói lại với người dùng cần bổ sung gì (link, lý do, đúng người duyệt); không đổi cách khác.

## Cuối
Trình tóm tắt thay đổi; `dp.py ghi-phien`. Thấy việc trễ/bị chặn → gợi ý `/dieu-phoi:kiem-tra-qua-han` hoặc `/dieu-phoi:dieu-phoi`.
