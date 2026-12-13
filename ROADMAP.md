# Lộ trình

## Phase 0 — Nghiên cứu và kiểm chứng nền tảng

**Trạng thái: hoàn thành, 2026-12-14.**

- Đã rà soát các nền tảng ban đầu, tìm kiếm thị trường tiếng Trung, điều khoản cấp quyền và mô hình doanh thu.
- Kết luận: chưa có căn cứ để phát hành phim toàn tập tại Việt Nam với chi phí bằng không; affiliate clip là hướng có thể thử sau khi xác minh offer và quyền.
- Kết quả: [reports/phase_0_report.md](reports/phase_0_report.md).

## Phase 1 — Affiliate, Dreagen MCP và doanh thu đầu tiên

**Trạng thái: một task Dreagen được tìm thấy; các bước dùng video đang chờ quyền và lựa chọn của người dùng.**

1. **Dreagen MCP:** đã thêm endpoint Streamable HTTP chính thức vào Codex sau khi sao lưu config; OAuth CLI báo thành công với scope đọc catalog, media và account. Lỗi tools/list 404 không tái hiện theo đúng handshake.
2. **Catalog:** task DramaBox promotion đang mở. Mô hình CPS; GEO, rate cụ thể của task, payout threshold và quyền bản địa hóa/chỉnh sửa chưa rõ. Không có task fixed-per-view hoặc task tạo nội dung phù hợp trong các truy vấn đã kiểm tra.
3. **Ecomobi:** hai offer short-drama công khai (Short Drama Apps và ReelShort), đều CPS; quy trình đăng ký và cách rút tại Việt Nam có hướng dẫn, nhưng ngưỡng follower, duyệt và Vietnam GEO cần xem trong tài khoản.
4. **Video/post đầu tiên:** chưa tạo vì chưa có asset và giấy phép cụ thể. Không đăng công khai.
5. **Pipeline:** đã tạo bộ khung local với Rights Verification fail-closed, FFmpeg, human approval, handoff thủ công và CSV tracking. Chưa chạy trên video.

### Điều kiện để Phase 1 sẵn sàng đăng

- Xác nhận campaign chấp nhận người đăng và khán giả ở Việt Nam.
- Có tài liệu bằng văn bản cho đúng asset, thời hạn, lãnh thổ, ngôn ngữ, nền tảng và cách dùng thương mại; xác nhận riêng dịch, phụ đề, lồng tiếng, cắt dựng và âm thanh.
- Xác nhận payout method, threshold, lịch và tỷ lệ/task reward.
- Có link tracking do nền tảng cấp.
- Người dùng xem và duyệt đúng bản video/caption trước khi tự đăng.

## Phase 2 — Nguồn phim có quyền

Chưa bắt đầu. Chỉ mở khi có title cụ thể và văn bản quyền bao gồm Việt Nam, tiếng Việt, kênh, thời hạn, quyền dịch/lồng tiếng/chỉnh sửa, thương mại, Content ID và quyền cấp lại (nếu cần).

## Phase 3 — Mở rộng automation

Chưa bắt đầu. Bộ khung Phase 1 chỉ chuẩn bị draft local, không gọi API trả phí và không tự đăng. Chỉ mở rộng sau khi campaign, quyền video và cơ chế tracking được xác minh.
