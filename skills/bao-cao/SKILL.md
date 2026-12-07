---
name: bao-cao
description: Module 05 – Báo cáo tiến độ và kết quả Marketing: báo cáo vận hành (Task, quá hạn, bị chặn, nhân sự, khối lượng, chờ duyệt, vấn đề) và báo cáo Marketing tổng hợp từ Agent Research/Content/Ads (kế hoạch và thực tế, vấn đề ảnh hưởng mục tiêu, việc ưu tiên, quyết định cần đưa ra); báo cáo hằng ngày/tuần/tháng; có thể cấu hình Claude Scheduled Tasks. Có nguồn dữ liệu cho mọi nhận định, không tự tạo số liệu. Dùng khi người dùng gõ /dieu-phoi:bao-cao, nói "báo cáo tuần", "báo cáo hôm nay", "báo cáo tháng", "tổng hợp kết quả marketing", "hẹn lịch gửi báo cáo".
argument-hint: "[ngày|tuần|tháng|vận hành|marketing]"
---

# /dieu-phoi:bao-cao

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Chọn loại
| Loại | Lệnh | Nội dung |
| --- | --- | --- |
| Hằng ngày | `dp.py bao-cao ngay` | việc cần làm, sắp đến hạn/quá hạn, bị chặn, cần quản lý duyệt |
| Hằng tuần | `dp.py bao-cao tuan` | tiến độ kế hoạch, Task theo nhân sự, vấn đề, kết quả Content/Ads từ Agent chuyên môn, ưu tiên tuần tới |
| Hằng tháng | `dp.py bao-cao thang` | mức hoàn thành kế hoạch, kết quả Marketing, nguồn lực, vấn đề lặp lại, đề xuất điều chỉnh |
| Vận hành | `dp.py bao-cao van-hanh` | A. báo cáo vận hành |
| Marketing | `dp.py bao-cao marketing` | B. kế hoạch vs thực tế + dữ liệu Tab 05 + quyết định cần đưa ra |
Thêm `--ghi` để lưu vào `bao-cao/Báo cáo <loại> – <kỳ>.md` (quy ước tên file của Buổi 6; người dùng đưa vào thư mục Drive "03. Dữ liệu & Báo cáo / KPI & Báo cáo hiệu quả"; Agent không tự tải lên Drive khi chưa được phép). Trước báo cáo tuần/tháng: `dp.py tien-do --ghi`.

Báo cáo tuần/tháng/Marketing có bảng **KPI: kế hoạch – thực tế – chênh lệch** (`dp.py kpi`): chênh lệch chỉ tính khi có cả hai số cùng đơn vị, kỳ; thiếu thì ghi "chưa tính". Cần bảng phẳng cho Dashboard → `/dieu-phoi:xuat-du-lieu`.

## Bước 2 – Kiểm tra nguồn trước khi viết
- Tab 05 trống/thiếu một Agent → ghi rõ "chưa nhận báo cáo của Agent …"; **không điền, không ước lượng**. Gợi ý `/dieu-phoi:nhan-bao-cao`.
- Số liệu khác kỳ/đơn vị/nguồn/loại dữ liệu → hiển thị riêng, **không cộng gộp**.
- Dữ liệu `Mô phỏng`/`Giả định` → giữ nhãn trong văn bản, không trình như kết quả thật.

## Bước 3 – Viết cho người quản lý
Mở đầu 3–4 dòng: tình hình, 1–2 điều quan trọng nhất, quyết định đang chờ. Mỗi nhận định ghi **(Nguồn: tab/Agent, kỳ)**.
Tách rõ: kế hoạch · thực tế · giả định · đề xuất. Không phân tích lại chuyên môn của Agent khác, không quy kết nguyên nhân kết quả; chỉ nêu "Agent Ads báo …".
Kết: **Quyết định cần quản lý đưa ra** và **việc ưu tiên kỳ tới** (ghi là đề xuất).

## Bước 4 – Báo cáo định kỳ (tuỳ chọn, cần phép)
Muốn chạy tự động: dùng Claude Scheduled Tasks. Chỉ tạo **khi người dùng đồng ý** lịch (ngày giờ) và quyền; prompt mẫu ở `templates/lich-bao-cao.md`.
Tác vụ định kỳ chỉ **đọc và lập báo cáo** vào `bao-cao/`; **không tự gửi** thông báo, không tự sửa dữ liệu. Muốn gửi báo cáo đi (email/chat) → người dùng bật riêng và duyệt từng lần.
`dp.py ghi-phien`.
