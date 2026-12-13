# Dreagen MCP — xác minh và tích hợp

**Kiểm tra:** 14-12-2026 (Asia/Bangkok). **Trạng thái:** đã thêm endpoint chính thức vào Codex và kiểm tra bằng các thao tác đọc.

## Nguồn và cấu hình

- Repository chính thức: [dreagen-ai/dreagen-short-drama-toolkit](https://github.com/dreagen-ai/dreagen-short-drama-toolkit). README nêu endpoint https://mcp.dreagen.ai/mcp, Streamable HTTP và OAuth 2.1. File cấu hình plugin chỉ trỏ tới endpoint này.
- Tài liệu chính thức: [Dreagen AI assistants](https://dreagen.ai/en/ai-assistants/), [Codex MCP](https://developers.openai.com/codex/mcp).
- Endpoint hiện dùng HTTPS chính thức trên tên miền dreagen.ai; không dùng endpoint thay thế.

Đã tạo bản sao trước khi thay đổi cấu hình Codex:

- Bản gốc: %USERPROFILE%\\.codex\\config.toml
- Bản sao: %USERPROFILE%\\.codex\\config.toml.bak.phase1-20261214
- Hash SHA-256 bản sao và bản gốc trùng nhau tại thời điểm tạo.
- Codex xác nhận server dreagen đang bật, transport streamable_http, URL đúng endpoint. Không lưu token hay mật khẩu vào repository.

Lệnh codex mcp login dreagen --scopes catalog:read,materials:read,account:read báo đăng nhập thành công. Scope không bao gồm ghi báo cáo, nhận task hoặc đăng bài. Không tạo tài khoản Dreagen, không nhận/claim task và không đăng bài.

## Điều tra lỗi HTTP 404

Phase 0 ghi nhận initialize thành công nhưng tools/list trả 404. Lần kiểm tra Phase 1 gửi đúng chuỗi Streamable HTTP:

1. POST initialize, Content-Type: application/json, Accept: application/json, text/event-stream, MCP-Protocol-Version: 2024-11-05.
2. Lưu Mcp-Session-Id trả về ở bước đầu.
3. Gửi notifications/initialized kèm session; máy chủ trả 202.
4. Gửi tools/list trên cùng endpoint với cùng session và phiên bản giao thức; máy chủ trả 200 cùng kết quả SSE.

Đã lặp lại tools/list và nhận 30 tool. README repository vẫn ghi 17 tool nên danh sách README đã cũ so với máy chủ.

**Nguyên nhân của 404 ban đầu chưa thể xác định chính xác:** báo cáo Phase 0 không lưu raw request/response headers và session ID. Thiếu session ID ở yêu cầu sau, thiếu thông báo initialized, sai Accept hoặc thiếu MCP-Protocol-Version là các điểm cần kiểm tra khi tái hiện lỗi, nhưng chưa có bằng chứng để kết luận yếu tố nào gây ra lần 404 cũ.

MCP có thể liệt kê schema công khai trước khi đăng nhập; các thao tác account/task cần OAuth. Thử nghiệm đã gọi các tool có annotation chỉ đọc search_plaza_tasks và get_plaza_task; không gọi tool có thay đổi trạng thái. Các tool claim_*, submit_*, update_post bị loại khỏi thử nghiệm.

## Catalog Dreagen và cơ hội đang mở

Các tìm kiếm đọc theo apocalypse, reincarnation, system, revenge, survival đều không có task khớp. Tìm thêm video, edit, view, incentive ở danh mục tạo nội dung cũng không có task khớp.

Từ khóa drama trả về task [DramaBox drama promotion](https://dreagen.ai/app/plaza/dbx2plz) (dbx2plz):

- Trạng thái hiển thị: đang mở, còn 1.000 suất; kênh được nêu gồm TikTok, YouTube, Facebook, Instagram.
- Mô hình: CPS, tính trên đơn hàng qua liên kết/mã của promoter. Task không nêu tỷ lệ cụ thể; hướng dẫn yêu cầu xem tỷ lệ theo phim trong Drama picks.
- Task không nêu GEO/quốc gia, ngưỡng lượt xem, định nghĩa hoàn chỉnh của đơn hợp lệ, ngưỡng rút hoặc lịch trả.
- Task hướng dẫn lấy promo kit (clip/tài nguyên, caption, liên kết) qua Drama picks. Task không đưa license cụ thể cho lãnh thổ, ngôn ngữ, thời hạn, dịch, phụ đề, lồng tiếng hay chỉnh sửa.
- Yêu cầu task có bật disclosure thương mại/tài trợ theo từng nền tảng và nộp link bài công khai. Không nhận task, không lấy tài nguyên, không tạo link.

Trang [Dreagen Commission](https://dreagen.ai/en/commission/) công bố mức tham khảo mặc định cho DramaBox: 85% phần commission mà nền tảng trả cho Dreagen khi tự tạo nội dung; 54% phần đó khi dùng clip dựng sẵn. Đây không phải phần trăm trực tiếp của toàn bộ tiền người xem nạp và chưa xác minh là rate cuối cùng của task dbx2plz; rate theo từng phim/task trong Drama picks mới là nguồn quyết định. Trang FAQ nói khoản ngoài Trung Quốc trả bằng USD, có thể dùng Payoneer; tiền thường rút được 1–2 tháng sau tháng phát sinh đơn hàng. Không thấy ngưỡng rút công khai. Xem [FAQ Dreagen](https://dreagen.ai/en/faq/).

Trang creators nói có posting incentive cho bài đủ điều kiện, mức hiện trước khi gửi. Tuy nhiên lần tìm catalog hiện tại không thấy task tạo nội dung nào phù hợp và không có khoản cố định cụ thể để tham gia.

## Quyền và giới hạn

Dreagen FAQ yêu cầu chỉ dùng footage được cung cấp hoặc cấp phép cho task; nhạc phải nằm trong tài liệu được cấp phép hoặc thư viện thương mại của nền tảng. Có clip trong promo kit không tự động chứng minh quyền dịch/lồng tiếng/chỉnh sửa ngoài phạm vi task. Cần xem điều khoản media của đúng phim trước khi sử dụng.

Không xử lý video hoặc đăng bài cho dbx2plz ở Phase 1 vì chưa nhận task, chưa xem được asset/tài liệu của phim, chưa xác minh GEO và phạm vi quyền, và chưa có liên kết theo dõi cá nhân.

## Nguồn giao thức

- [MCP Streamable HTTP transport specification](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports)
- [MCP authorization specification](https://modelcontextprotocol.io/specification/2025-03-26/basic/authorization)
- [Codex MCP documentation](https://developers.openai.com/codex/mcp)
