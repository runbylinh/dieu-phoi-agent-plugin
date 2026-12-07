---
name: xuat-du-lieu
description: Xuất dữ liệu công việc và tiến độ thành các bảng phẳng chỉ đọc (công việc, tiến độ, điểm nghẽn, kiểm tra dữ liệu, kế hoạch, báo cáo Agent, KPI, bảng nguồn-và-kỳ) để Dashboard Marketing Buổi 6 dùng làm nguồn "Công việc", hoặc đẩy lên Google Sheets/Drive. Dùng khi người dùng gõ /dieu-phoi:xuat-du-lieu, nói "xuất dữ liệu cho dashboard", "đưa dữ liệu công việc vào dashboard", "xuất bảng tiến độ", "lấy KPI để dựng dashboard".
argument-hint: "[thư mục đích]"
---

# /dieu-phoi:xuat-du-lieu

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md` và `${CLAUDE_PLUGIN_ROOT}/references/buoi-6.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Làm gì
`dp.py xuat-dashboard [--thu-muc <đường dẫn>]` (mặc định `dieu-phoi-workspace/dashboard-data/`) ghi 8 file CSV (UTF-8), **chỉ đọc**, tính đến ngày chạy (thêm `--ngay` ở trước lệnh nếu cần ngày khác):

| File | Dùng cho màn hình Dashboard |
| --- | --- |
| `cong-viec.csv` | Task + Quá hạn, Số ngày trễ, Task phía sau chưa xong |
| `tien-do.csv` | Tổng quan, theo nhân sự/nhóm/chiến dịch |
| `diem-nghen.csv` | Điểm nghẽn đầu nguồn và ảnh hưởng |
| `kiem-tra-du-lieu.csv` | Màn hình "Dữ liệu": lỗi/thiếu/cảnh báo |
| `ke-hoach.csv` | Hoạt động và thời hạn |
| `bao-cao-agent.csv` | Dữ liệu Agent Research/Content/Ads nhận được (kèm Loại dữ liệu) |
| `kpi.csv` | Kế hoạch – Thực tế – Chênh lệch |
| `nguon-va-ky.csv` | Số dòng từng bảng + cờ **NGUỒN TRỐNG** |

## Quy tắc
- Nguồn trống → Dashboard phải hiện "chưa có dữ liệu", **không hiện số 0**. Đọc `nguon-va-ky.csv` để biết.
- Giữ cột Loại dữ liệu (Mô phỏng/Giả định/Thực tế) để Dashboard không trộn.
- Đây là số **công việc/tiến độ** (Buổi 5). Số kết quả Marketing (chi phí, Inbox, đơn, doanh thu) do các Agent chuyên môn/nguồn bán hàng cung cấp; Agent 04 không tự tạo hay suy ra.
- Muốn đẩy lên Google Sheets: làm theo `references/google-sheets.md` hoặc dán vào tab "Công việc" của file Dashboard — **xin phép trước khi ghi** vào file của người dùng.
- Dùng với `/dieu-phoi:bao-cao`: báo cáo lưu ở `bao-cao/` theo tên "Báo cáo <loại> – <kỳ>".
