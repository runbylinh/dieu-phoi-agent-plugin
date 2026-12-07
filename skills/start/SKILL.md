---
name: start
description: Bộ điều phối Trợ lý Điều phối Marketing — khôi phục ngữ cảnh đầu phiên (đọc trạng thái workspace, đề xuất chờ duyệt, ghi chú phiên trước), tóm tắt tình hình và đề xuất bước tiếp theo, chạy đúng lệnh con. Dùng khi người dùng gõ /dieu-phoi:start, nói "tiếp tục điều phối", "tình hình dự án đang thế nào", "hôm nay cần làm gì", hoặc yêu cầu việc điều phối mà chưa rõ bước nào.
argument-hint: "[yêu cầu]"
---

# /dieu-phoi:start

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Có workspace chưa?
`dieu-phoi-workspace/ho-so.json` chưa có → chạy `/dieu-phoi:setup`. Có rồi → `dp.py status`.

## Bước 2 – Tóm tắt 6 dòng (từ kết quả status, không thêm số)
Dự án; số Task theo trạng thái; đề xuất đang chờ duyệt; đầu vào còn thiếu; ghi chú phiên gần nhất; việc nên làm tiếp.
Có đề xuất chờ duyệt → nhắc trước tiên (đây là thứ đang chặn tiến độ).

## Bước 3 – Chọn lệnh
| Người dùng muốn | Lệnh |
| --- | --- |
| Có Marketing Plan, cần kế hoạch thực thi | `/dieu-phoi:lap-ke-hoach` |
| Hoạt động → Task | `/dieu-phoi:phan-ra-cong-viec` |
| Ai làm việc gì | `/dieu-phoi:giao-viec` |
| Cập nhật trạng thái, xem tiến độ, lọc việc | `/dieu-phoi:theo-doi` |
| Việc trễ/sắp đến hạn | `/dieu-phoi:kiem-tra-qua-han` |
| Bị chặn, ảnh hưởng dây chuyền | `/dieu-phoi:dieu-phoi` |
| Báo cáo ngày/tuần/tháng, báo cáo Marketing | `/dieu-phoi:bao-cao` |
| Có thay đổi (dời hạn, đổi người, đổi mục tiêu) | `/dieu-phoi:cap-nhat-ke-hoach` |
| Agent Research/Content/Ads gửi báo cáo | `/dieu-phoi:nhan-bao-cao` |
| Quản lý duyệt/từ chối đề xuất | `/dieu-phoi:duyet` |
| Quyết định cải tiến đã duyệt cần giao việc (Buổi 6) | `/dieu-phoi:cai-tien` |
| Cấp dữ liệu công việc cho Dashboard (Buổi 6) | `/dieu-phoi:xuat-du-lieu` |

## Cuối phiên
`dp.py ghi-phien "đã làm …; đang chờ …"` để phiên sau nối tiếp được.
