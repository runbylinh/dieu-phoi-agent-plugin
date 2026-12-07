---
name: cap-nhat-ke-hoach
description: Module 06 – Cập nhật kế hoạch (replanning) khi có thay đổi: kiểm tra Task và hoạt động bị ảnh hưởng, đánh giá tác động Timeline, đề xuất điều chỉnh thứ tự, phân bổ lại nguồn lực, deadline mới do người phụ trách cung cấp; tạo đề xuất, người quản lý duyệt, ghi lịch sử thay đổi và theo dõi sau duyệt. Dùng khi người dùng gõ /dieu-phoi:cap-nhat-ke-hoach, nói "dời deadline", "đổi người phụ trách", "mục tiêu thay đổi", "hoãn task", "kế hoạch có thay đổi".
argument-hint: "[mô tả thay đổi]"
---

# /dieu-phoi:cap-nhat-ke-hoach

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

## Bước 1 – Hiểu thay đổi
Mục tiêu hoặc điều kiện nào đã đổi (mốc chiến dịch, ngân sách, nhân sự, đầu ra Agent chuyên môn, sự cố)? Hỏi đủ: **cái gì đổi, từ khi nào, ai quyết**. Thay đổi mục tiêu/KPI/ngân sách → chỉ ghi khi người quản lý quyết (`dp.py ho-so dat … --nguoi-duyet`); Agent không tự đổi và không tự tính lại ngân sách.

## Bước 2 – Phân tích ảnh hưởng (chưa ghi gì)
| Thay đổi | Lệnh |
| --- | --- |
| Dời deadline Task (ngày mới do người phụ trách/quản lý nêu) | `dp.py thay-doi doi-han <Task> --deadline-moi YYYY-MM-DD --ly-do "…" [--keo-theo]` |
| Đổi người phụ trách | `dp.py thay-doi doi-nguoi <Task> --nguoi "<tên có ở Tab 03>" --ly-do "…"` (hiện khối lượng người nhận) |
| Tạm dừng Task | `dp.py thay-doi tam-dung <Task> --ly-do "…"` |
| Thêm/sửa nhiều Task | `dp.py nhap-ke-hoach …` hoặc `dp.py de-xuat …` |
Mỗi lệnh liệt kê **Task phía sau bị ảnh hưởng** và tạo đề xuất PD-xxxx (chưa áp dụng). `--keo-theo` kèm đề xuất dời các Task phía sau **cùng số ngày** — chỉ là gợi ý, quản lý sửa được; Task chưa có deadline không bị tự đặt.
Thêm: `dp.py dieu-phoi`, `dp.py timeline`; nêu tác động đến hoạt động/chiến dịch; KPI/ngân sách chỉ **nêu có thể bị ảnh hưởng**, không tính hộ.

## Bước 3 – Trình phương án
Phương án A/B (nếu có), tác động từng phương án, điều cần xác nhận. Quản lý chọn → `dp.py duyet PD-xxxx --nguoi-duyet … --trich "<nguyên văn>"` (hoặc `tu-choi`). Đề xuất bị từ chối cũng được ghi lịch sử.
Mọi thay đổi quan trọng phải có người quản lý xác nhận; chưa rõ → hỏi lại.

## Bước 4 – Sau duyệt
`dp.py lich-su` kiểm tra đã ghi (giá trị cũ → mới, lý do, người phê duyệt, trích lời). Soạn nội dung thông báo cho người bị ảnh hưởng để người dùng tự gửi. Phiên sau: xác nhận việc đã thực hiện (`dp.py dieu-phoi`, `dp.py qua-han`). `dp.py ghi-phien`.
