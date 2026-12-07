---
name: kiem-tra-qua-han
description: Tìm công việc quá hạn, sắp đến hạn, chờ duyệt, bị chặn và Task chưa có deadline, kèm số Task phía sau bị ảnh hưởng; không tự đặt deadline hay gán lỗi cá nhân. Dùng khi người dùng gõ /dieu-phoi:kiem-tra-qua-han, nói "việc nào quá hạn", "sắp đến hạn", "kiểm tra deadline", "việc nào chờ duyệt".
argument-hint: "[ngày YYYY-MM-DD] [số ngày sắp đến hạn]"
---

# /dieu-phoi:kiem-tra-qua-han

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

1. `dp.py qua-han [--sap-han N]` (thêm `--ngay YYYY-MM-DD` ở trước lệnh nếu kiểm tra theo ngày khác hôm nay). Báo rõ **ngày tính**.
2. Trình các nhóm: Quá hạn (kèm số ngày trễ, số Task phía sau bị ảnh hưởng) · Sắp đến hạn · Chờ duyệt (ai duyệt, có link chưa) · Bị chặn (lý do **đã ghi nhận**) · Chưa có Deadline.
3. Task **Chờ duyệt quá hạn**: nút thắt là người duyệt, không phải người làm — nói đúng như vậy.
4. Task chưa có Deadline: hỏi người quản lý/người phụ trách; **không tự đặt**.
5. Đề xuất tiếp: có việc bị chặn/trễ có Task phía sau → `/dieu-phoi:dieu-phoi`; cần dời hạn → `/dieu-phoi:cap-nhat-ke-hoach`.
Không tự đổi deadline/trạng thái, không nhắn người làm. Người dùng muốn nhắc việc → soạn nội dung để họ tự gửi.
