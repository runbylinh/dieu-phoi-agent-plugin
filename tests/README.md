# Kiểm thử

`python3 -m unittest discover -s tests -v` (cần Python 3.9+). Mỗi lệnh chạy bằng tiến trình riêng trên workspace tạm (nạp từ `templates/demo/rbl-watch`), ngày "hôm nay" cố định 2026-12-14.

| Tình huống Buổi 5 | Lớp kiểm thử |
| --- | --- |
| 1. Nhận mục tiêu chiến dịch | T01 |
| 2–4. Nhận Research Report, Content Plan, Media Plan | T02_04 |
| 5. Tạo Execution Plan | T05 |
| 6. Phân rã và giao Task | T06 |
| 7–8. Theo dõi sản xuất Content, đăng tải/phân phối | T07 |
| 9. Trạng thái Ads từ Agent Ads | T02_04 (trạng thái khác → chỉ tạo đề xuất) |
| 10. Inbox và xử lý đơn (Task chưa có người nhận) | T06, T08_12 |
| 11. Phát hiện Task bị chặn | T08_12 (đầu nguồn, ảnh hưởng dây chuyền) |
| 12. Báo cáo tuần | T08_12 |
| 13. Cập nhật kế hoạch khi phát sinh | T13 |
| Lưu trạng thái qua nhiều phiên, Sheets, không xoá | T14 |
| Không hard-code case | T15 |
| Tích hợp Buổi 6: xuất Dashboard, KPI, cải tiến | T16 |

Kiểm tra chính xác: Task, Deadline (dời +7 ngày, Task không có hạn không bị đặt), Dependency (không tồn tại, vòng), báo cáo (nguồn, nhãn, không bịa số).
