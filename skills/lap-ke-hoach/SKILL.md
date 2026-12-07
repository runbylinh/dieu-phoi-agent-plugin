---
name: lap-ke-hoach
description: Module 01 – Lập kế hoạch thực thi: đọc mục tiêu, Marketing Plan, KPI, ngân sách đã duyệt, timeline, đầu ra của Agent Research/Content/Ads và nguồn lực; xác định hoạt động, chia theo tháng/tuần, đầu ra từng hoạt động, việc phải làm trước và phụ thuộc, phát hiện kế hoạch thiếu đầu vào hoặc chưa khả thi; tạo Execution Plan và Marketing Activity Timeline (Tab 01) trình người quản lý duyệt. Dùng khi người dùng gõ /dieu-phoi:lap-ke-hoach, nói "lập kế hoạch thực thi", "chuyển marketing plan thành kế hoạch", "lên timeline hoạt động".
argument-hint: "[tên chiến dịch hoặc link kế hoạch]"
---

# /dieu-phoi:lap-ke-hoach

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`). Đọc thêm `references/phoi-hop.md`.

Agent **không** làm lại Research/Content Strategy/Media Plan; chỉ tổ chức các kế hoạch đó thành một kế hoạch thực thi chung.

## Bước 1 – Đọc đầu vào
`dp.py dau-vao` và `dp.py ho-so xem`. Đọc Marketing Plan/Content Plan/Media Plan người dùng đưa. Thiếu đầu vào quan trọng (mục tiêu, timeline, kế hoạch chuyên môn) → liệt kê, hỏi, **dừng** nếu không thể lập có căn cứ.
Phân biệt khi ghi: đã xác nhận · giả định · chưa có.

## Bước 2 – Xác định hoạt động
Chia kế hoạch thành các **hoạt động chính** theo nhóm (ví dụ: Sản phẩm, Content, Kênh, Ads, Bán hàng, Quản lý — theo đúng kế hoạch người dùng, không áp khuôn).
Mỗi hoạt động: Activity ID (ví dụ `<DỰ ÁN>-A1`), Project ID, Campaign ID, Mục tiêu, Hoạt động, **Đầu ra kiểm tra được**, Thời hạn (chỉ lấy từ mốc chiến dịch/timeline người dùng cung cấp; thiếu → để trống), Nhóm phụ trách.
Chia theo tháng/tuần dựa trên mốc có thật; xác định việc phải làm trước và phụ thuộc giữa các hoạt động.

## Bước 3 – Tự kiểm tra tính khả thi
Nêu rõ (không sửa hộ): hoạt động thiếu đầu ra; thiếu thời hạn; hoạt động có phụ thuộc nhưng thời hạn sớm hơn việc trước; nhóm phụ trách chưa có người ở Tab 03; thiếu đầu ra của Agent Research/Content/Ads mà hoạt động cần; kế hoạch vượt timeline/nguồn lực người dùng đã khai.

## Bước 4 – Trình và ghi
Trình **Execution Plan** (bảng hoạt động) + **các vấn đề thiếu đầu vào/chưa khả thi**.
Tạo đề xuất: `dp.py de-xuat them --tab ke-hoach --key RW-A1 --set "Project ID=…" --set "Hoạt động=…" --set "Đầu ra=…" --set "Thời hạn=…" --set "Nhóm phụ trách=…" --ly-do "Lập Execution Plan"` (nhiều hoạt động: lập file CSV rồi `dp.py nhap-ke-hoach --tab ke-hoach --file …`).
Người quản lý duyệt → `dp.py duyet …` (giao thức ở quy-tac.md mục 4). Sau duyệt: `dp.py timeline` hiển thị **Marketing Activity Timeline**; `dp.py kiem-tra`.
Cuối: `dp.py ghi-phien`. Bước tiếp: `/dieu-phoi:phan-ra-cong-viec`.
