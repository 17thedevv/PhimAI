# Trạng thái dự án

**Cập nhật:** 14-12-2026 (Asia/Bangkok)
**Giai đoạn:** Phase 2 — Social Media Growth
**Mục tiêu hiện tại:** xây dựng kênh phim AI tiếng Việt, thử định dạng và tích lũy người xem. Affiliate, Dreagen/Ecomobi và website đang tạm dừng.

## Đã hoàn thành trong Phase 2

- Đọc lại trạng thái và báo cáo Phase 0/1 trước khi đổi mục tiêu; giữ nguyên các tài liệu đó làm lịch sử.
- Nghiên cứu kênh Việt có view công khai, thời lượng, genre và format; tổng hợp vào [nghiên cứu Phase 2](research/phase2_social_growth.md).
- Tìm chính sách hợp tác/rights cho nguồn phim Trung Quốc: chưa tìm thấy catalog miễn phí có giấy phép rõ cho Việt Nam, tiếng Việt, biên tập và phân phối công khai. Không tải/ghi lại/xử lý footage.
- Tạo [pipeline Phase 2](scripts/phase2_pipeline.py) có quyền fail-closed, xác minh SHA-256, faster-whisper, xuất JSON cho Codex dịch, tạo phụ đề, TTS VieNeu local, dựng preview dọc bằng FFmpeg, human approval, metadata đăng thủ công và metrics CSV.
- Chọn công cụ: faster-whisper 1.2.1 (MIT) và VieNeu-TTS 3.8.7 (Apache-2.0 theo model card; không dùng API hosted); loại ZeroTTS preset khỏi phát hành vì model card chỉ cho evaluation/demo.
- Cài FFmpeg/FFprobe 9.1 build local, checksum khớp upstream; cài dependencies Python vào `.venv` (đã bị Git ignore).
- Soạn bộ nhận diện “Ngày Tái Sinh”, SVG logo/banner, channel description, pilot teaser script, caption và lịch thử trong [brand kit](brand/channel_kit.md).
- Tạo pilot motion-comic nguyên bản 32,32 giây, 720×1280/20 fps, bằng hình tự vẽ, VieNeu-TTS local và FFmpeg; SRT tiếng Việt đi kèm. Bản nháp chỉ nằm trong `local/drafts/`, chưa đăng. Kịch bản không dùng phim/footage hay âm thanh bên thứ ba.
- Cập nhật [ROADMAP](ROADMAP.md), hướng dẫn [automation](automation/README.md) và quy tắc project.

## Blocker và giới hạn hiện tại

- Chưa có title/video Trung Quốc kèm quyền tái phân phối/Việt hóa đủ scope. Vì vậy chưa có video Việt hóa hợp pháp từ nguồn Trung Quốc.
- Chưa có title/video Trung Quốc kèm quyền tái phân phối/Việt hóa đủ scope; pipeline nguồn được triển khai nhưng chưa chạy trên phim có license.
- Không chạy bộ test theo yêu cầu phát triển hiện tại. Chưa đăng nội dung hoặc tạo tài khoản mạng xã hội.
- Tên “Ngày Tái Sinh” là đề xuất; chưa kiểm tra handle/trademark, chưa tạo hoặc đăng ký tài khoản.

## Bước tiếp theo

1. Người dùng xem và duyệt bản pilot cùng caption; chỉ tự đăng sau khi phê duyệt nội dung và kênh.
2. Nếu chọn nguồn Trung Quốc: lấy văn bản license từ chủ sở hữu/đơn vị được ủy quyền, bảo đảm scope VN/tiếng Việt/nền tảng và quyền chuyển thể; xác minh bằng template pipeline trước khi nhận asset.
3. Dùng [tracker metrics](automation/README.md) để nhập snapshot analytics gốc; so sánh retention và follows trên mỗi 1.000 lượt xem.
4. Kiểm tra tên/handle và tạo kênh do người dùng tự thao tác.

## Tệp chính

- [Báo cáo Phase 2](reports/phase_2_report.md)
- [Nghiên cứu kênh, định dạng và quyền](research/phase2_social_growth.md)
- [Bộ nhận diện và nội dung](brand/channel_kit.md)
- [Pipeline Python](scripts/phase2_pipeline.py)
- [Hướng dẫn chạy pipeline](automation/README.md)
- [Báo cáo Phase 0](reports/phase_0_report.md)
- [Báo cáo Phase 1](reports/phase_1_report.md)
