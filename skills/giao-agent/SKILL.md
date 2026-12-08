---
name: giao-agent
description: Điều phối các Agent chuyên môn (Research, Content, Ads, Thiết kế ảnh, Video) từ Task trong Tab 02 — gợi ý Task nào nên giao cho Agent nào và lệnh nào, soạn phiếu giao việc (lệnh, Brief lấy từ Task, thư mục làm việc, đầu ra mong đợi, điểm dừng duyệt, việc làm sau khi Agent chạy xong) để người phụ trách chạy; chỉ chạy hộ khi người dùng đồng ý cho đúng Task đó. Dùng khi người dùng gõ /dieu-phoi:giao-agent, nói "giao task này cho agent ads/content/research", "task nào dùng agent nào", "soạn lệnh cho agent", "điều phối các agent", "chạy luôn task RW-02 bằng agent content".
argument-hint: "[ds | Task ID] [--lenh /ads:media-plan]"
---

# /dieu-phoi:giao-agent

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/quy-tac.md` và `${CLAUDE_PLUGIN_ROOT}/references/phoi-hop.md`. Lệnh dưới đây là `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dp.py" --ws dieu-phoi-workspace …` (viết tắt `dp.py`).

Agent Điều phối **giao việc và theo dõi**, không thay Agent chuyên môn làm việc chuyên môn và **không duyệt thay ai**. Người phụ trách Task vẫn là một người thật.

## Mức 2 — soạn phiếu (mặc định)
1. `dp.py giao-agent ds`: bảng Task chưa xong kèm Agent và lệnh gợi ý (theo `templates/agent-map.json`, hoặc `dieu-phoi-workspace/agent-map.json` nếu có — file này được ưu tiên). Chỉ là gợi ý; Task không khớp thì ghi "chưa khớp".
2. Người dùng chọn Task (và lệnh nếu có nhiều lựa chọn): `dp.py giao-agent soan <Task ID> [--lenh /ads:media-plan] [--agent ads]`. Lệnh in và lưu phiếu `nhap/giao-agent/<Task ID>.md` gồm: Agent, lệnh, thư mục làm việc của Agent, đầu ra mong đợi, điểm dừng duyệt của Agent đó, cảnh báo (Task phụ thuộc chưa xong, thiếu người phụ trách/người duyệt/Deadline), đầu ra của Task phụ thuộc và Brief dán cho Agent. Lệnh **không đổi Tab 01–06** và không đổi trạng thái Task.
3. Thư mục làm việc của Agent (`workspace_agent.<ads|content|research|design|video>`) lấy từ `ho-so.json`; chưa có thì phiếu ghi THIẾU: hỏi người dùng đường dẫn rồi thêm khoá đó vào `ho-so.json`, không tự đoán.
4. Trình phiếu cho người dùng. Người phụ trách mở phiên/chạy lệnh của Agent kia với Brief trong phiếu.
5. Khi Agent kia xong: đưa link đầu ra vào Task (`/dieu-phoi:theo-doi <Task> chuyển Chờ duyệt, link …`), số liệu/báo cáo vào Tab 05 (`/dieu-phoi:nhan-bao-cao`). Người duyệt ghi trên Task xác nhận thì Task mới Hoàn thành.

## Mức 3 — chạy hộ (chỉ khi người dùng cho phép đúng Task đó)
Chỉ khi người dùng nói rõ "chạy luôn Task <ID>" (hoặc tương đương) **sau khi đã xem phiếu**:
- Phiếu phải ghi "Cho phép tự chạy … có". Lệnh đánh dấu **KHÔNG** (`/ads:meta-setup`, `/ads:tiktok-setup`, `/ads:scale`, `/content-agent:produce`, `/content-agent:track`, thiết kế, video) thì người dùng tự chạy; không chạy hộ.
- Gọi đúng lệnh trong phiếu bằng công cụ Skill (hoặc subagent của plugin đó nếu có), với đúng Brief trong phiếu. Mỗi lần chạy là một lần xin phép riêng; sự đồng ý cho Task này không áp dụng cho Task khác.
- Dừng ở mọi điểm duyệt của Agent đó (Duyệt 01–04 của Content, D0–D6 của Ads, duyệt phạm vi của Research). **Không bao giờ trả lời thay người dùng** ở các điểm này, không bật quảng cáo, không đổi ngân sách, không đăng bài.
- Agent đó chưa cài, hoặc báo lỗi/thiếu dữ liệu: dừng, báo lại nguyên văn; không chuyển sang việc khác.
- Chạy xong chỉ cập nhật Task qua `theo-doi` như bước 5 ở trên (Chờ duyệt kèm link), không đánh Hoàn thành.

Ghi một dòng vào nhật ký phiên (`dp.py ghi-phien`) cho mỗi lần chạy hộ: Task nào, lệnh nào, người dùng cho phép lúc nào.
