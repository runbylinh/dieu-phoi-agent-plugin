---
name: dieu-phoi
description: Module 04 – Điều phối và xử lý phát sinh (chức năng quan trọng nhất): phát hiện điểm nghẽn đầu nguồn, Task phụ thuộc bị ảnh hưởng dây chuyền, đánh giá ảnh hưởng đến hoạt động/chiến dịch/timeline, nhóm cần phối hợp, đề xuất thứ tự ưu tiên, điều chỉnh timeline, phân bổ lại công việc; tách nguyên nhân đã ghi nhận và giả thuyết; theo dõi việc xử lý sau khi duyệt. Dùng khi người dùng gõ /dieu-phoi:dieu-phoi, nói "điều phối", "việc nào đang nghẽn", "vì sao chiến dịch chậm", "ảnh hưởng gì nếu task này trễ".
argument-hint: "[Task ID hoặc chiến dịch]"
---

# /dieu-phoi:dieu-phoi

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Phân tích
`dp.py dieu-phoi` (+ `--ngay` nếu cần). Kết quả: bảng **Task ID | Trạng thái | Vấn đề | Ảnh hưởng | Việc tiếp theo | Người cần xác nhận**, chuỗi ảnh hưởng theo tầng, đề xuất thứ tự ưu tiên.
Script đi ngược Dependency tới **đầu nguồn**: Task bị chặn/trễ mà còn chờ việc trước thì điểm nghẽn thật là việc trước. Xếp theo số Task phía sau bị ảnh hưởng.
Ví dụ chuỗi: Content chưa xong Creative → Ads chưa thể thiết lập → Campaign chậm → Timeline chiến dịch có nguy cơ lệch.

## Bước 2 – Diễn giải (đừng dán nguyên bảng)
- **Đã ghi nhận** (lấy từ cột Lý do bị chặn/báo cáo) vs **Giả thuyết** (Agent suy ra). Giả thuyết cần hỏi người phụ trách để xác minh.
- Ảnh hưởng: hoạt động nào, chiến dịch nào, Deadline sớm nhất phía sau. **Không tự tính ngày hoàn thành mới** — chỉ nêu mốc cần giữ.
- Nhóm cần phối hợp: lấy từ Nhóm công việc/Người duyệt của Task đầu nguồn và Task phía sau.
- Không quy lỗi cá nhân; không đoán nguyên nhân ngoài dữ liệu.

## Bước 3 – Đề xuất xử lý (chỉ đề xuất)
1. Thứ tự ưu tiên xử lý (đầu nguồn trước).
2. Phương án: gỡ chặn nào, ai xác nhận gì; có thể làm song song gì để giảm chờ (ví dụ chuẩn bị tư vấn khi chờ duyệt); đề xuất dời hạn/đổi thứ tự/đổi người → dùng `/dieu-phoi:cap-nhat-ke-hoach` (tạo đề xuất kèm phân tích ảnh hưởng).
3. Quyết định cần quản lý đưa ra, từng câu hỏi một.
**Không tự đổi người phụ trách/Deadline/trạng thái.**

## Bước 4 – Theo dõi sau duyệt
Đề xuất đã duyệt → ghi lịch sử → phiên sau kiểm tra lại: `dp.py de-xuat ds`, `dp.py dieu-phoi` xem điểm nghẽn đã được xử lý chưa; nói rõ cái nào đã gỡ, cái nào còn. `dp.py ghi-phien`.
