# Làm việc với Google Sheets

Nguồn dữ liệu chính của phiên bản đầu là **một file Google Sheets, 6 tab, tên tab đúng như dưới**. Trong máy là 6 CSV tương ứng (`data/`).
Agent **không giả định** có quyền truy cập: kiểm tra trước.

| Tab trên Sheets | CSV | Chiều đồng bộ |
| --- | --- | --- |
| 01 KẾ HOẠCH THỰC THI | 01-ke-hoach-thuc-thi.csv | hai chiều (qua đề xuất) |
| 02 TASK MANAGEMENT | 02-task-management.csv | hai chiều (qua đề xuất) |
| 03 NHÂN SỰ & NGUỒN LỰC | 03-nhan-su-nguon-luc.csv | hai chiều (qua đề xuất) |
| 04 TIẾN ĐỘ | 04-tien-do.csv | chỉ đẩy lên (bảng suy ra từ Tab 02, tính lại mỗi lần) |
| 05 BÁO CÁO MARKETING | 05-bao-cao-marketing.csv | chỉ đẩy lên; dữ liệu vào bằng `nhan-bao-cao` |
| 06 LỊCH SỬ THAY ĐỔI | 06-lich-su-thay-doi.csv | chỉ đẩy lên (chỉ Agent ghi, không xoá) |

**File có sẵn dùng tên tab khác** (vd file "Vận hành Marketing" của khoá: `13a. Kế hoạch thực thi`, `13b. Task`, `13c. Nhân sự & nguồn lực`, `13d. Tiến độ`, `13e. Báo cáo Marketing`, `13f. Lịch sử thay đổi`): thêm vào `ho-so.json` khoá `ten_tab_sheets`, ví dụ `{"ke-hoach": "13a. Kế hoạch thực thi", "task": "13b. Task", "nhan-su": "13c. Nhân sự & nguồn lực", "tien-do": "13d. Tiến độ", "bao-cao": "13e. Báo cáo Marketing", "lich-su": "13f. Lịch sử thay đổi"}`. `sheet xuat` và `sheet nhap` dùng tên này; cột và thứ tự cột giữ nguyên.

## Bước 0 – Kiểm tra kết nối
Tìm công cụ connector Google Sheets (tên gần `get_values`, `update_values`, `get_spreadsheet`, `update_spreadsheet`); công cụ chưa nạp thì dùng ToolSearch để nạp.
- **Có:** hỏi người dùng link file Sheets (lưu vào `ho-so.json` bằng khoá `sheets_url`, loại `Thực tế`; link chỉ ở máy người dùng, không đưa vào repo).
  Chạy `get_spreadsheet` (chỉ đọc) kiểm tra đủ 6 tab.
- **Chưa có:** nói rõ chưa nối; hướng dẫn kết nối connector Google Sheets của Claude; trong lúc đó vẫn làm việc bằng CSV (`dp.py sheet xuat` tạo file để người dùng tự nhập vào Sheets bằng File → Import).
- Thiếu tab: **hỏi người dùng** trước khi thêm tab (sửa cấu trúc file của họ).

## Đẩy lên Sheets (local → Sheets)
1. `dp.py sheet xuat` → `sheets-out/<tab>.json` (mỗi file có `range` và `values` gồm cả hàng tiêu đề).
2. **Xin phép người dùng** (ghi vào file của họ) rồi với từng tab: `update_values` với đúng `range` và `values` trong file.
   Tab dài → chia đợt ≤ 100 dòng. Tab có ít dòng hơn lần trước: xoá phần dư bằng `batch_clear_values` — chỉ khi người dùng đồng ý.
3. Báo lại: tab nào, bao nhiêu dòng.

## Kéo về (Sheets → local)
1. `get_values` đọc từng tab (vd `'02 TASK MANAGEMENT'!A1:W500`), lưu kết quả JSON vào `nhap/<tab>.json`.
2. `dp.py sheet nhap --tab task --file nhap/<tab>.json` → so với bản local, **tạo đề xuất** (thêm/sửa dòng). Dòng có trên máy mà thiếu trên Sheets **không bị xoá**, chỉ được báo.
3. Trình đề xuất cho người quản lý duyệt như mọi thay đổi khác. Đổi Status → Hoàn thành, đổi người/hạn trên Sheets vẫn phải qua kiểm tra khi duyệt (đủ Link đầu ra, đúng Người duyệt).

Tab 04, 05, 06 không nhập ngược từ Sheets (suy ra hoặc chỉ Agent ghi).

## Giới hạn đã biết (bản 0.1.0)
Phần đọc/ghi Google Sheets qua connector được thiết kế theo lệnh `sheet xuat/nhap` đã kiểm thử bằng file JSON, **chưa kiểm thử trên Google Sheets thật** trong bản này. Lần đầu dùng: thử với một file Sheets nháp.
