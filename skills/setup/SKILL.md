---
name: setup
description: Cài Trợ lý Điều phối Marketing cho một dự án/chiến dịch — tạo workspace (6 tab CSV + hồ sơ + đề xuất + trạng thái), nạp bộ mẫu (tùy chọn), thu hồ sơ đầu vào (mục tiêu, KPI, ngân sách đã duyệt, timeline, Marketing Plan, nhân sự và năng lực, quy trình duyệt), kiểm tra kết nối Google Sheets, liệt kê dữ liệu còn thiếu mà không tự điền. Dùng khi người dùng gõ /dieu-phoi:setup, nói "cài agent điều phối", "tạo dự án mới", "nối google sheets", "kiểm tra đầu vào", hoặc khi lệnh khác báo chưa có workspace.
argument-hint: "[tên dự án/chiến dịch]"
---

# /dieu-phoi:setup

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Workspace
Thư mục người dùng đang mở: `dp.py init --ten "<tên dự án>"` (đã có thì không ghi đè).
Người dùng muốn thử/học: `dp.py seed rbl-watch` — nạp **dữ liệu mô phỏng** (nhãn "Mô phỏng"); không dùng cho dự án thật. Dự án thật bắt đầu từ workspace trống.

## Bước 2 – Hồ sơ đầu vào (hỏi từng nhóm, ngắn; không tự điền)
Mỗi thông tin người dùng đưa → `dp.py ho-so dat khoá=giá trị --loai <Thực tế|Giả định|…> --nguon "<lấy từ đâu>"`.
Khoá chuẩn: `project_id`, `ten_du_an`, `muc_tieu`, `kpi`, `ngan_sach_duyet`, `timeline_bat_dau`, `timeline_ket_thuc`, `marketing_plan` (link/file), `quy_trinh_duyet`.
Marketing Plan / Content Plan / Media Plan / báo cáo Research: đọc file hoặc link người dùng đưa, ghi vào `tai-lieu/` hoặc link trong hồ sơ.
Nhân sự (tên/vai trò, năng lực, khối lượng, quyền hạn): chỉ ghi cái người dùng nói → `dp.py de-xuat them --tab nhan-su --key NS-01 --set "Tên nhân sự=…" --set "Vai trò=…" … --ly-do "…"` rồi duyệt.
Thiếu mục nào → **để trống và ghi "chưa cung cấp"**.

## Bước 3 – Kiểm tra đầu vào
`dp.py dau-vao` → danh sách [có]/[THIẾU]. Trả lại người dùng đúng danh sách đó (kèm ví dụ cách cung cấp), chưa tạo Task ở bước này.

## Bước 4 – Google Sheets
Làm theo `references/google-sheets.md` Bước 0. Chưa nối → vẫn dùng CSV, nói rõ.

## Bước 5 – Báo cáo
5 dòng: đã có, còn thiếu, kết nối Sheets, lệnh nên chạy tiếp (thường `/dieu-phoi:lap-ke-hoach`). `dp.py ghi-phien`.
