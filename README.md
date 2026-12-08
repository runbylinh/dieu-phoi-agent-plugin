# Trợ lý Điều phối Marketing (Agent 04) — Run By Linh

*Marketing Planning & Coordination Agent* — plugin Claude Code, tiếng Việt, xây theo phương pháp Fullstack Marketing T12/26 (Buổi 5).

Dùng ở **Buổi 5** (điều phối vận hành) và nối sang **Buổi 6** (đo lường, Dashboard, cải tiến): xem `references/buoi-6.md`.

Giúp Fullstack Marketer, Marketing Manager/Team Leader, chủ SME/Startup: **chuyển Marketing Plan thành kế hoạch thực thi → phân rã và giao việc → theo dõi → điều phối điểm nghẽn → báo cáo vận hành và Marketing → cập nhật kế hoạch có lưu lịch sử.**
Không phải hệ thống Project Management phức tạp: 6 tab Google Sheets, 6 trạng thái, một nguồn Task duy nhất.

## Vị trí trong hệ 4 Agent
| Agent | Phụ trách |
| --- | --- |
| 01 Nghiên cứu thị trường | Research, khách hàng, Insight, cơ hội |
| 02 Nội dung & Phát triển kênh | Content Strategy, Calendar, sản xuất, phân phối |
| 03 Quảng cáo | Media Plan, triển khai và phân tích Meta/TikTok Ads |
| **04 Điều phối (plugin này)** | Execution Plan, Task, tiến độ, điều phối, báo cáo |

**Agent 04 không làm thay ba Agent kia**: không research, không viết Content Strategy, không lập Media Plan, không phân tích lại hiệu quả quảng cáo. Chỉ nhận đầu ra, chuyển thành công việc, theo dõi, tổng hợp. Chi tiết: `references/phoi-hop.md`.

## Cài đặt (Claude Code)
Cần: Claude Code, **Python 3.9+** (script chỉ dùng thư viện chuẩn, không cài thêm gói, không cần API key).

```bash
claude plugin marketplace add runbylinh/dieu-phoi-agent-plugin
claude plugin install dieu-phoi@dieu-phoi-dev
```
(repo private: cần đăng nhập GitHub có quyền xem repo.) Hoặc từ thư mục đã tải về: `claude plugin marketplace add ./dieu-phoi-agent-plugin`.
Mở phiên Claude Code **mới** trong thư mục làm việc của dự án, gõ `/dieu-phoi:start`.

## Lệnh
| Lệnh | Việc |
| --- | --- |
| `/dieu-phoi:start` | Khôi phục ngữ cảnh, đề xuất bước tiếp |
| `/dieu-phoi:setup` | Tạo workspace, thu hồ sơ đầu vào, nối Google Sheets |
| `/dieu-phoi:lap-ke-hoach` | Execution Plan + Timeline hoạt động |
| `/dieu-phoi:phan-ra-cong-viec` | Hoạt động → Task |
| `/dieu-phoi:giao-viec` | Đề xuất phân công (chờ xác nhận) |
| `/dieu-phoi:theo-doi` | Tiến độ, lọc, cập nhật trạng thái |
| `/dieu-phoi:kiem-tra-qua-han` | Quá hạn / sắp đến hạn / chờ duyệt / bị chặn |
| `/dieu-phoi:dieu-phoi` | Điểm nghẽn và ảnh hưởng dây chuyền |
| `/dieu-phoi:bao-cao` | Báo cáo ngày/tuần/tháng, vận hành, Marketing |
| `/dieu-phoi:cap-nhat-ke-hoach` | Replanning (dời hạn, đổi người, tạm dừng…) |
| `/dieu-phoi:nhan-bao-cao` | Nhận dữ liệu từ Agent Research/Content/Ads |
| `/dieu-phoi:duyet` | Duyệt/từ chối đề xuất |
| `/dieu-phoi:giao-agent` | Gợi ý Task nào giao cho Agent nào (Research, Content, Ads, Thiết kế, Video), soạn phiếu giao việc có Brief lấy từ Task; chạy hộ chỉ khi được phép đúng Task đó |
| `/dieu-phoi:cai-tien` | Quyết định cải tiến đã duyệt → Task hành động + Task đánh giá lại KPI (Buổi 6) |
| `/dieu-phoi:xuat-du-lieu` | Bảng phẳng chỉ đọc cho Dashboard Marketing (Buổi 6) |

## Dữ liệu: 6 tab, liên kết bằng ID thống nhất
`Project ID` → `Campaign ID` → `Activity ID` (Tab 01) → `Task ID` (Tab 02, cột Dependency trỏ Task ID khác) → `Employee ID`/tên (Tab 03) → Tab 04 suy ra từ Tab 02 → Tab 05 nhận báo cáo (khớp Project/Campaign/Task ID) → Tab 06 ghi mọi thay đổi theo Task ID.

| Tab | Nội dung |
| --- | --- |
| 01 KẾ HOẠCH THỰC THI | Hoạt động, đầu ra, thời hạn, nhóm phụ trách |
| 02 TASK MANAGEMENT | Task đủ 16 trường theo yêu cầu + Mô tả, Đầu vào, Lý do bị chặn, Xác nhận bởi/Ngày, Mã quyết định, Ngày đánh giá lại, Loại dữ liệu |
| 03 NHÂN SỰ & NGUỒN LỰC | Nhân sự, năng lực, khối lượng, số Task đang phụ trách (tự tính) |
| 04 TIẾN ĐỘ | Theo tổng/nhân sự/nhóm/chiến dịch (tự tính, không nhập tay) |
| 05 BÁO CÁO MARKETING | Dữ liệu từ 3 Agent chuyên môn |
| 06 LỊCH SỬ THAY ĐỔI | Ngày, đối tượng, trường, giá trị cũ/mới, lý do, người phê duyệt, trích lời xác nhận |

Trong máy: `dieu-phoi-workspace/data/*.csv` (+ `ho-so.json`, `de-xuat.json`, `trang-thai.json`, `nhat-ky-phien.md`, `bao-cao/`). Mọi lệnh nằm trong `scripts/dp.py` (`dp.py --help`).
Mỗi dòng có cột **Loại dữ liệu**: `Thực tế · Mô phỏng · Giả định · Đề xuất · Quyết định đã duyệt`.

## Kiểm soát phê duyệt
- Mọi thay đổi Kế hoạch/Task/Nhân sự đi qua **đề xuất `PD-xxxx` → người quản lý duyệt (`--nguoi-duyet` + `--trich` nguyên văn) → ghi + Lịch sử**. Từ chối cũng được ghi.
- Nguyên tử: một đề xuất có lỗi thì không ghi gì.
- **Hoàn thành ≠ đã làm xong**: người làm báo xong → *Chờ duyệt* (bắt buộc có Link đầu ra); chỉ đúng *Người duyệt* của Task mới đưa được sang *Hoàn thành*; Task phụ thuộc phải xong trước.
- Không có lệnh xoá. Không tự tạo Deadline/nhân sự; không tự đổi ngân sách; không tự gửi thông báo.
- Kiểm tra tự động (`dp.py kiem-tra`): trùng Task, thiếu đầu ra, chưa có người, người không có ở Tab 03, Dependency sai/vòng, Deadline mâu thuẫn, hoàn thành thiếu bằng chứng, quá tải, hoạt động chưa phân rã…

## Google Sheets
Kết nối qua connector Google Sheets của Claude (đọc/ghi giá trị), **không lưu khoá/token trong mã nguồn**. Chưa nối thì vẫn làm việc bằng CSV (`dp.py sheet xuat` tạo JSON/CSV để nhập vào Sheets). Quy trình đẩy lên/kéo về: `references/google-sheets.md`.
**Lưu ý:** phần nối Google Sheets thật chưa được kiểm thử trong bản 0.1.0 (đã kiểm thử bằng file JSON); thử trên file nháp trước.

## Báo cáo
`dp.py bao-cao ngay|tuan|thang|van-hanh|marketing` — mọi nhận định có nguồn (tab/Agent/kỳ), nhãn loại dữ liệu, không cộng gộp số khác kỳ/đơn vị/nguồn, không tự tạo số. Báo cáo định kỳ bằng Claude Scheduled Tasks (chỉ đọc + lập báo cáo, không tự gửi): `templates/lich-bao-cao.md`.

## Dùng thử với RBL Watch (dữ liệu mô phỏng)
```bash
mkdir thu-dieu-phoi && cd thu-dieu-phoi
python3 /đường/dẫn/plugin/scripts/dp.py --ws dieu-phoi-workspace init --ten "Thử RBL Watch"
python3 /đường/dẫn/plugin/scripts/dp.py --ws dieu-phoi-workspace seed rbl-watch
python3 /đường/dẫn/plugin/scripts/dp.py --ngay 2026-12-14 --ws dieu-phoi-workspace dieu-phoi
```
Bộ mẫu ở `templates/demo/rbl-watch/` (9 Task, 6 hoạt động, 5 nhân sự, 4 báo cáo — toàn bộ nhãn *Mô phỏng*, tên nhân sự là "Nhân sự A…E (mô phỏng)"). Lõi không chứa dữ liệu case; muốn thêm bộ mẫu khác chỉ cần thêm thư mục trong `templates/demo/`.

## Kiểm thử
```bash
python3 -m unittest discover -s tests -v
```
33 kiểm thử theo 13 tình huống Buổi 5 (nhận mục tiêu, Research/Content/Media Plan, Execution Plan, phân rã và giao Task, theo dõi sản xuất, phân phối, trạng thái Ads, Inbox và đơn, Task bị chặn, báo cáo tuần, replanning) + lưu trạng thái qua nhiều phiên (mỗi lệnh là một tiến trình) + không hard-code case + tích hợp Buổi 6 (xuất Dashboard, KPI, cải tiến). Chi tiết: `tests/README.md`.

## Cấu trúc
```
.claude-plugin/   plugin.json, marketplace.json
skills/           15 lệnh /dieu-phoi:*
scripts/dp.py     lõi dữ liệu (Python stdlib)
references/       quy-tac, phoi-hop, google-sheets, buoi-6
templates/        demo/rbl-watch, lich-bao-cao.md, mau-goi-bao-cao.json
tests/            test_dp.py
```
