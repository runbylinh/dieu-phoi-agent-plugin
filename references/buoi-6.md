# Dùng Agent Điều phối ở Buổi 6 (Đo lường và cải tiến)

Buổi 5 = công việc, deadline, người phụ trách, nguồn lực, điểm nghẽn **vận hành**. Buổi 6 = kết quả Marketing, KPI, ngân sách, Lead, đơn, doanh thu.
Agent 04 cung cấp **dữ liệu tiến độ**; Dashboard kết nối các nguồn để đánh giá toàn hệ thống. Agent 04 **không** làm thay: đọc hiệu quả quảng cáo, quy gán đơn về Content/Campaign, tính doanh thu.

| Việc ở Buổi 6 | Agent 04 làm | Không làm |
| --- | --- | --- |
| Tổ chức Drive: 3 thư mục | Báo cáo lưu ở `bao-cao/`, tên "Báo cáo <loại> – <kỳ>"; người dùng đặt vào "02. Triển khai / Kế hoạch & tiến độ công việc" (file Task) và "03. Dữ liệu & Báo cáo / KPI & Báo cáo hiệu quả" | Tự tạo/di chuyển thư mục Drive |
| Google Sheets "Dữ liệu & Dashboard Marketing" 8 tab (01. Content … 07. Nhật ký quyết định, 08. Dashboard) | Không tạo bảng trùng. File Task 6 tab của Agent 04 là nguồn "công việc"; in sẵn dòng cho 07. Nhật ký quyết định | Ghi sang file khác khi chưa được phép |
| KPI + Data Dictionary | Nhận KPI từ Agent chuyên môn (chi_so, gia_tri, muc_tieu, don_vi, ky, nguon); `dp.py kpi` = Kế hoạch/Thực tế/Chênh lệch/Nguồn/Kỳ đo | Tự đặt KPI, tự tính khi thiếu số hoặc khác đơn vị/kỳ |
| Dashboard 6 màn hình | `dp.py xuat-dashboard` cấp bảng phẳng chỉ đọc cho màn Tổng quan, Dữ liệu, và nguồn "Công việc"; `nguon-va-ky.csv` cho biết nguồn trống | Dựng giao diện Dashboard |
| Đọc báo cáo, tìm điểm nghẽn | Điểm nghẽn **công việc** (`/dieu-phoi:dieu-phoi`); tổng hợp báo cáo Marketing có nguồn | Kết luận nguyên nhân kết quả Marketing |
| Quyết định cải tiến → hành động | `/dieu-phoi:cai-tien`: Task hành động + Task đánh giá lại KPI, theo dõi tới hạn | Tự duyệt quyết định cải tiến |

Quy tắc xuyên suốt giữ nguyên: không tự tạo số liệu/deadline/nhân sự; phân biệt Thực tế · Mô phỏng · Giả định · Đề xuất · Quyết định đã duyệt; mọi thay đổi qua đề xuất và người quản lý duyệt.
