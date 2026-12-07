---
name: cai-tien
description: Biến quyết định cải tiến đã được duyệt (Buổi 6: vấn đề, bằng chứng, giả thuyết, hành động, người duyệt, KPI kiểm tra, ngày đánh giá lại) thành Task hành động và Task đánh giá lại KPI trong Tab 02, gắn mã quyết định, trình duyệt và in dòng để ghi vào Decision Log của file dữ liệu Marketing. Dùng khi người dùng gõ /dieu-phoi:cai-tien, nói "giao việc cải tiến", "quyết định này cần làm gì", "đặt lịch đánh giá lại KPI", "theo dõi cải tiến sau khi duyệt".
argument-hint: "[mã quyết định hoặc mô tả quyết định]"
---

# /dieu-phoi:cai-tien

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md` và `${CLAUDE_PLUGIN_ROOT}/references/buoi-6.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

Agent **không phân tích hiệu quả Marketing** để rút ra quyết định (đó là Dashboard, Agent Ads, người quản lý). Lệnh này chỉ **chuyển quyết định đã được duyệt thành công việc có người, hạn, tiêu chí** và đảm bảo có buổi đánh giá lại.

## Bước 1 – Thu đủ 8 mục từ người dùng (hỏi phần thiếu, không tự điền)
Mã quyết định (vd QD-01, trùng mã với dòng ở `07. Nhật ký quyết định` nếu đã có) · Vấn đề · **Bằng chứng** (dữ liệu căn cứ, ghi nguồn) · Giả thuyết (ghi rõ chưa kiểm chứng) · Hành động · **KPI kiểm tra lại** · **Người duyệt quyết định + câu duyệt nguyên văn** · **Ngày đánh giá lại** (do người quản lý/lịch chiến dịch đưa; không tự đặt).
Quyết định chưa được người quản lý duyệt → **dừng**, không tạo Task.
Người phụ trách (nếu đã chọn) phải có ở Tab 03; chưa chọn → để trống, giao ở `/dieu-phoi:giao-viec`.

## Bước 2 – Tạo đề xuất
`dp.py cai-tien --ma QD-01 --van-de "…" --bang-chung "…" --gia-thuyet "…" --hanh-dong "…" --kpi-kiem-tra "…" --nguoi-duyet-qd "<tên>" --trich-qd "<nguyên văn>" --ngay-danh-gia-lai YYYY-MM-DD --task-id <PREFIX>-NN [--nguoi-phu-trach "…"] [--deadline YYYY-MM-DD] [--project-id …] [--campaign-id …] [--activity-id …]`
Kết quả: đề xuất PD-xxxx gồm **2 Task**:
- `<task-id>`: hành động cải tiến; Completion Criteria có "KPI kiểm tra lại: …"; Mô tả ghi vấn đề/bằng chứng/giả thuyết/ai duyệt.
- `<task-id>-DG`: đánh giá lại KPI, Deadline = ngày đánh giá lại, phụ thuộc Task hành động.

## Bước 3 – Duyệt và ghi
Trình đề xuất; người quản lý xác nhận → `dp.py duyet PD-xxxx --nguoi-duyet … --trich …` (giao thức quy-tac.md mục 4).
Lệnh in sẵn **một dòng cho tab 07. Nhật ký quyết định** (Ngày · Vấn đề · Dữ liệu căn cứ · Quyết định · Người duyệt · Kết quả kiểm tra). Agent **không tự ghi** sang file "Dữ liệu Marketing tổng hợp"; hỏi người dùng rồi mới dùng connector ghi (hoặc người dùng tự dán).

## Bước 4 – Sau khi đến hạn
Đến ngày đánh giá lại: Task `-DG` xuất hiện ở `/dieu-phoi:kiem-tra-qua-han`. Số liệu kỳ sau do Agent chuyên môn/Dashboard cung cấp (`/dieu-phoi:nhan-bao-cao`); `dp.py kpi` hiện kế hoạch – thực tế – chênh lệch. Kết luận Giữ/Sửa/Mở rộng/Dừng do người quản lý quyết, rồi cập nhật "Kết quả kiểm tra" trong Decision Log.
`dp.py ghi-phien`.
