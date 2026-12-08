# Phối hợp với ba Agent chuyên môn

```
Agent 01 Nghiên cứu thị trường ─┐
Agent 02 Nội dung & Phát triển kênh ─┼─►  Agent 04 Điều phối  ─► Execution Plan · Task · Tiến độ · Báo cáo · Replanning
Agent 03 Quảng cáo ─────────────┘             ▲
                                              └─ người quản lý duyệt mọi thay đổi quan trọng
```

Agent chuyên môn **không** xây Task Database riêng: họ gửi cập nhật theo cấu trúc dưới đây, Agent 04 ghi vào nguồn Task chung.

## Gói báo cáo chuẩn (JSON) — `dp.py nhan-bao-cao --file goi.json`
```json
{
  "nguon": "Agent Quảng cáo",
  "loai": "Ads Report",
  "ky": "2026-W50",
  "items": [
    {
      "project_id": "…", "campaign_id": "…", "task_id": "…",
      "ten_cong_viec": "…", "dau_ra": "…", "trang_thai": "Đang làm",
      "deadline": "2026-12-30", "van_de": "…", "link": "https://…",
      "chi_so": "…", "gia_tri": "…", "muc_tieu": "…", "don_vi": "…",
      "loai_du_lieu": "Thực tế"
    }
  ]
}
```
- `loai` ∈ `Research Report` · `Content Report` · `Ads Report` · `Marketing KPI` · `Campaign Status` · `Vấn đề và đề xuất`.
- Mỗi item cần ít nhất một trong: `ten_cong_viec` (trạng thái công việc), `chi_so` (+ `gia_tri`) (số liệu), `van_de`.
- `trang_thai` ∈ 6 trạng thái chuẩn. Nếu khác Tab 02 → tạo **đề xuất** cập nhật Task, không tự đổi.
- `loai_du_lieu` ∈ Thực tế · Mô phỏng · Giả định · Đề xuất · Quyết định đã duyệt (thiếu → "Chưa xác định" + cảnh báo).
- Nhận lại cùng gói hai lần → bỏ qua dòng trùng. Số liệu thiếu giá trị bị từ chối (không tự tạo số).

## Chuyển báo cáo chuyên môn thành gói
Khi người dùng dán/đính kèm báo cáo của một Agent (file, Sheets, văn bản):
1. Đọc đúng những gì báo cáo ghi; chuyển thành `items`, **giữ nguyên số liệu và kỳ**; không phân tích lại, không làm tròn, không suy diễn nhân quả.
2. Gì báo cáo không nói → để trống (không điền).
3. Chạy `nhan-bao-cao`, đọc cảnh báo, báo người dùng.

## Việc nào thuộc Agent nào
| Cần | Chuyển tới |
| --- | --- |
| Nghiên cứu thị trường, khách hàng, Insight | Agent 01 Nghiên cứu thị trường (vd plugin masterplan-agent, content-agent research) |
| Content Strategy, Calendar, viết, sản xuất, phân phối | Agent 02 Nội dung & Phát triển kênh (plugin content-agent; ảnh: design-agent; video: video-edit) |
| Media Plan, thiết lập và tối ưu Ads | Agent 03 Quảng cáo (plugin ads) |
Plugin chưa cài: Agent 04 vẫn chạy trên dữ liệu người dùng cung cấp; nói rõ phần đó chưa có nguồn.

## Giao việc cho Agent chuyên môn (v0.3.0)
Agent Điều phối không gọi ngầm Agent khác. `giao-agent` soạn phiếu (lệnh + Brief từ Task + điểm dừng duyệt), người phụ trách chạy; đầu ra quay về qua `theo-doi` (link) và `nhan-bao-cao` (số liệu). Chạy hộ chỉ theo từng Task người dùng cho phép và không với lệnh có `"tu_chay": false` trong `templates/agent-map.json`. Điểm duyệt của từng Agent (Content Duyệt 01–04, Ads D0–D6, Research duyệt phạm vi) luôn do người dùng trả lời.
