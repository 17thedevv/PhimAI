# PhimAI — Social Media Growth

Dự án đang tập trung xây dựng kênh phim AI tiếng Việt về tận thế, sinh tồn, trọng sinh, hệ thống và phản công. Affiliate, Dreagen/Ecomobi và phát triển website đang tạm dừng.

Phase 2 đã bổ sung nghiên cứu định dạng/kênh, bộ nhận diện kênh, pipeline local có chốt quyền, tracker metrics và pilot motion-comic nguyên bản. Chưa có source phim Trung Quốc với văn bản cấp quyền phù hợp; pilot là bản nháp local, chưa đăng.

## Bắt đầu

- [PROJECT_STATUS.md](PROJECT_STATUS.md): trạng thái và blocker.
- [ROADMAP.md](ROADMAP.md): mục tiêu Phase 2 và cổng quyền.
- [reports/phase_2_report.md](reports/phase_2_report.md): kết quả nghiên cứu/triển khai.
- [research/phase2_social_growth.md](research/phase2_social_growth.md): kênh, format, source rights và công cụ local.
- [brand/channel_kit.md](brand/channel_kit.md): tên đề xuất, mô tả, nhận diện, kịch bản/caption.
- [scripts/create_original_pilot.py](scripts/create_original_pilot.py): dựng pilot gốc bằng Pillow, VieNeu-TTS local và FFmpeg.
- `local/drafts/ten_phut_truoc_ngay_zero.mp4`: video nháp; thư mục local được Git ignore.
- [automation/README.md](automation/README.md): setup và lệnh pipeline local.

## Nguyên tắc vận hành

Không nạp tiền, không dùng API trả phí, không giả tương tác, không vượt bảo vệ nội dung. Chỉ xử lý đúng asset có văn bản cho phép; pipeline không tải media và không đăng bài. Người dùng duyệt bản dựng trước khi tự đăng.

Các kết quả Phase 0/1 được lưu làm lịch sử trong [reports](reports/); không tiếp tục nghiên cứu affiliate ở Phase 2.
