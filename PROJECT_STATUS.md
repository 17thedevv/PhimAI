# Trạng thái dự án

**Cập nhật:** 2026-12-14 (Asia/Bangkok)  
**Giai đoạn:** Phase 0 hoàn thành; Phase 1 đã nghiên cứu và tích hợp MCP ở chế độ đọc. Chưa có video được cấp quyền đủ rõ để sản xuất hoặc đăng.

## Kết luận hiện tại

- Dreagen MCP đã được thêm vào cấu hình Codex qua endpoint chính thức. Bản sao trước thay đổi: [config.toml.bak.phase1-20261214](C:/Users/84387/.codex/config.toml.bak.phase1-20261214).
- Lỗi HTTP 404 của tools/list không tái hiện khi dùng đúng chuỗi Streamable HTTP và session ID; lần thử mới trả HTTP 200. Không đủ log để quy nguyên nhân cho một lỗi cụ thể.
- Đã kiểm tra Dreagen bằng các công cụ catalog chỉ đọc. Tìm được task DramaBox mở nhưng chưa có GEO, rate cụ thể theo task, payout threshold hay giấy phép dịch/chỉnh sửa. Không tìm thấy task fixed-per-post hoặc per-valid-view khớp các truy vấn nội dung hiện tại.
- Ecomobi Passio công khai hai offer phim ngắn CPS, đăng ký Standard miễn phí và rút về ngân hàng nội địa theo hướng dẫn chung. Chưa xác minh được account review, GEO Việt Nam trong dashboard hoặc follower threshold áp dụng cho short-drama offer.
- Chưa nhận được footage hoặc văn bản quyền cho task cụ thể. Không tạo video, link affiliate, hoặc bài đăng; không nhận task hay hợp đồng.
- Đã thêm một pipeline local có chốt quyền. Pipeline hiện sẽ dừng vì rights manifest chưa được xác minh.

## Các bước cần người dùng thực hiện

1. Tự đăng ký Passio tại [account.passio.eco/register](https://account.passio.eco/register), xác minh email, liên kết kênh thật và xem campaign Short Drama/ReelShort trong dashboard.
2. Trước khi chọn offer, kiểm tra Vietnam GEO, điều kiện follower/account, media rules, ngưỡng rút, thuế và lịch thanh toán trên tài khoản.
3. Với Dreagen, xem trang task [DramaBox promotion](https://dreagen.ai/app/plaza/dbx2plz) và chi tiết phim trong Drama Picks. Chỉ claim khi đã đọc rate và quyền cụ thể; không gửi mật khẩu/mã đăng nhập trong chat.
4. Sau khi có văn bản cho phép dùng video tại Việt Nam, bằng tiếng Việt, trên kênh đã chọn, cập nhật rights manifest để pipeline có thể xử lý một bản sao được cấp quyền.

## Tệp kết quả

- [Báo cáo Phase 1](reports/phase_1_report.md)
- [Nghiên cứu Ecomobi](research/ecomobi.md)
- [Nghiên cứu Dreagen MCP](research/dreagen_mcp.md)
- [Pipeline local](automation/README.md)

Xem thêm [ROADMAP.md](ROADMAP.md) và các tài liệu trong thư mục research.
