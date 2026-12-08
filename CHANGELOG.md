# Changelog

## 0.3.0

- `/dieu-phoi:giao-agent` (`dp.py giao-agent ds|soan`): điều phối Agent chuyên môn. Gợi ý Agent và lệnh cho Task theo `templates/agent-map.json` (có thể chép vào workspace để chỉnh), soạn phiếu giao việc `nhap/giao-agent/<Task>.md` với Brief lấy từ Task, thư mục làm việc (`workspace_agent` trong `ho-so.json`), đầu ra mong đợi, điểm dừng duyệt và cảnh báo. Không đổi Tab 01–06, không tự chạy; chạy hộ (Mức 3) chỉ theo từng Task người dùng cho phép, không với lệnh đánh dấu tay, và không bao giờ duyệt thay. 15 lệnh, 40 test.

## 0.2.1

- `ho-so.json` nhận khoá `ten_tab_sheets` để khớp tên tab của file Google Sheets có sẵn (vd `13b. Task`); thêm 1 test (34 test).

## 0.2.0 — tích hợp Buổi 6
- `/dieu-phoi:xuat-du-lieu` (`dp.py xuat-dashboard`): 8 bảng phẳng chỉ đọc cho Dashboard, có cờ NGUỒN TRỐNG.
- `/dieu-phoi:cai-tien` (`dp.py cai-tien`): quyết định cải tiến đã duyệt → Task hành động + Task đánh giá lại KPI (Tab 02 thêm cột Mã quyết định, Ngày đánh giá lại); in dòng cho Decision Log, không tự ghi file khác.
- `dp.py kpi`: Kế hoạch – Thực tế – Chênh lệch, chỉ tính khi đủ số cùng đơn vị/kỳ; thêm vào báo cáo tuần/tháng/Marketing.
- Tên file báo cáo theo quy ước Buổi 6: `Báo cáo <loại> – <kỳ>.md`.
- `references/buoi-6.md`; 33 kiểm thử.

## 0.1.0
- 12 lệnh `/dieu-phoi:*` (8 lệnh theo yêu cầu + start, setup, nhan-bao-cao, duyet).
- Lõi `scripts/dp.py` (Python stdlib): 6 tab CSV, đề xuất → duyệt → ghi + lịch sử, kiểm tra dữ liệu, quá hạn, điểm nghẽn và ảnh hưởng dây chuyền, tiến độ, timeline, báo cáo ngày/tuần/tháng/vận hành/Marketing, nhận báo cáo Agent chuyên môn, replanning, xuất/nhập Google Sheets (qua JSON), lưu trạng thái qua phiên.
- Bộ mẫu `rbl-watch` (mô phỏng) + 29 kiểm thử.
- Chưa kiểm thử: đọc/ghi Google Sheets thật qua connector; cài qua marketplace GitHub; Claude Scheduled Tasks.
