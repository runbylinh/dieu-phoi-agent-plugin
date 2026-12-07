# Mẫu lịch báo cáo định kỳ (Claude Scheduled Tasks)

Chỉ tạo khi người dùng **đồng ý** lịch và quyền. Tác vụ định kỳ **chỉ đọc và lập báo cáo** vào `dieu-phoi-workspace/bao-cao/`:
không tự gửi thông báo, không sửa Task/kế hoạch, không duyệt đề xuất.

Thư mục làm việc của tác vụ = thư mục chứa `dieu-phoi-workspace/`. Plugin `dieu-phoi` đã cài.

## Hằng ngày (đề xuất: 08:30 các ngày làm việc)
```
Đọc dieu-phoi-workspace bằng plugin dieu-phoi. Chạy `dp.py status`, rồi `dp.py bao-cao ngay --ghi`.
Nếu Google Sheets đã nối: kéo dữ liệu mới bằng `get_values` rồi `dp.py sheet nhap` (chỉ tạo đề xuất, không áp dụng).
Chỉ lưu báo cáo vào bao-cao/. Không gửi tin nhắn, không sửa Task, không duyệt đề xuất.
Cuối cùng ghi `dp.py ghi-phien` một dòng: báo cáo ngày đã lập, số đề xuất đang chờ duyệt.
```

## Hằng tuần (đề xuất: thứ Sáu 16:00)
```
Dùng plugin dieu-phoi trong workspace này. Chạy `dp.py tien-do --ghi` rồi `dp.py bao-cao tuan --ghi`.
Báo rõ nguồn dữ liệu và kỳ; nếu Tab 05 thiếu báo cáo của Agent Research/Content/Ads thì ghi "chưa nhận", không điền.
Không gửi, không sửa dữ liệu, không duyệt đề xuất.
```

## Hằng tháng (đề xuất: ngày làm việc cuối tháng 16:00)
```
Dùng plugin dieu-phoi trong workspace này. Chạy `dp.py tien-do --ghi` rồi `dp.py bao-cao thang --ghi`.
Không gửi, không sửa dữ liệu, không duyệt đề xuất.
```

Muốn gửi báo cáo đi (email/chat): bật riêng, duyệt từng lần; Agent không tự gửi.
