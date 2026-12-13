# Lộ trình PhimAI

## Phase 0 — Khảo sát ban đầu

**Hoàn thành — 14-12-2026.** Nghiên cứu nền tảng, thị trường phim ngắn AI Trung Quốc, điều khoản và mô hình phân phối. Kết quả lưu trong [báo cáo Phase 0](reports/phase_0_report.md).

## Phase 1 — Affiliate và Dreagen/Ecomobi

**Đã hoàn tất theo phạm vi Phase 1; tạm dừng mở rộng.** Đã kiểm thử Dreagen MCP chỉ đọc và ghi nhận offer Ecomobi. Chưa có video/offer đủ quyền để đăng. Báo cáo lịch sử: [Phase 1](reports/phase_1_report.md). Không tiếp tục nghiên cứu affiliate trong Phase 2.

## Phase 2 — Tăng trưởng kênh phim AI tiếng Việt

**Đang thực hiện — 14-12-2026.**

1. Nghiên cứu kênh/định dạng có view công khai; hoàn tất báo cáo đối thủ, nhịp kể và content tests.
2. Tìm source phim Trung Quốc có giấy phép công khai: hiện chưa có candidate miễn phí với quyền Việt Nam, dịch/lồng tiếng/chỉnh sửa và phân phối công khai.
3. Xây pipeline local: license gate → nhận dạng lời thoại → xuất tệp để Codex dịch → TTS local → SRT → FFmpeg preview → người dùng duyệt → gói metadata đăng thủ công → CSV tăng trưởng. **Đã triển khai; FFmpeg/dependencies local đã cài. Chưa chạy trên phim Trung Quốc có license.**
4. Chuẩn bị nhận diện kênh, mô tả, pilot script, caption và lịch thử nghiệm.
5. **Đã tạo** video pilot motion-comic gốc 32,32 giây, 720×1280/20 fps, bằng hình tự tạo và TTS local; SRT tiếng Việt đi kèm. Bản nháp nằm trong `local/drafts/`, chưa đăng. Xem và duyệt trước khi phát hành.
6. Theo dõi views, retention, engagement và tăng followers theo từng nền tảng.

**Cổng quyền:** video nguồn chỉ được đưa vào pipeline sau khi có giấy phép bằng văn bản cho đúng asset, bên cấp có thẩm quyền, VN, tiếng Việt, kênh, thời hạn, download hợp pháp, dịch, phụ đề, lồng tiếng, chỉnh sửa, phân phối và kiếm tiền. Script fail-closed nếu thiếu trường hoặc SHA-256 không khớp.

**Cổng đăng:** chỉ tạo gói đăng sau khi người dùng đã xem/approve đúng hash của preview. Xuất bản công khai luôn do người dùng thực hiện thủ công.

## Hướng đã tạm dừng

Affiliate, Dreagen, Ecomobi và phát triển website/dashboard đều tạm dừng. Tài liệu Phase 0/1 chỉ giữ làm lịch sử, không tiếp tục nghiên cứu lại trong Phase 2.
