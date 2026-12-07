---
name: nhan-bao-cao
description: Nhận dữ liệu từ ba Agent chuyên môn (Research, Content, Ads) theo cấu trúc thống nhất (Project ID, Campaign ID, Task ID, tên công việc, đầu ra, trạng thái, deadline, vấn đề, link), ghi vào Tab 05 Báo cáo Marketing, đối chiếu với Tab 02 và tạo đề xuất cập nhật Task khi trạng thái khác. Dùng khi người dùng gõ /dieu-phoi:nhan-bao-cao, dán/đính kèm báo cáo của Agent Research/Content/Ads, hoặc nói "nhận báo cáo", "cập nhật kết quả ads/content/research vào báo cáo".
argument-hint: "[file/link báo cáo hoặc dán nội dung]"
---

# /dieu-phoi:nhan-bao-cao

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`). Đọc thêm `references/phoi-hop.md` (cấu trúc gói báo cáo chuẩn).

1. Xác định **nguồn** (Agent nào), **loại** (Research Report | Content Report | Ads Report | Marketing KPI | Campaign Status | Vấn đề và đề xuất) và **kỳ dữ liệu**. Không rõ → hỏi.
2. Chuyển nội dung người dùng đưa thành JSON `nhap/goi-<nguồn>-<kỳ>.json` theo cấu trúc chuẩn: **chép đúng** số liệu, trạng thái, link; không phân tích lại, không tính tổng, không làm tròn, không suy nguyên nhân. Chỗ báo cáo không có → bỏ trống. Gắn `loai_du_lieu` đúng thực tế (báo cáo thật = Thực tế; số bài tập = Mô phỏng; ước tính = Giả định).
3. `dp.py nhan-bao-cao --file nhap/goi-….json`. Đọc cảnh báo (thiếu Loại dữ liệu, Task ID không có ở Tab 02, trạng thái lạ) và báo lại.
4. Nếu script tạo đề xuất cập nhật Task (trạng thái Agent báo khác Tab 02): trình quản lý như mọi đề xuất, **không tự áp dụng**.
5. Vấn đề cần xử lý do Agent báo → liệt kê; cân nhắc `/dieu-phoi:dieu-phoi`.
6. `dp.py ghi-phien`.
