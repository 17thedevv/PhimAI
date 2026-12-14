# Báo cáo Phase 2 — Social Media Growth (lịch sử)

> **Đã bị thay thế ngày 14-12-2026:** chủ dự án từ chối pilot motion-comic tự sản xuất và chuyển sang Phase 2.1 — Source First. Không tiếp tục sáng tác/tạo phim AI, dùng pilot, phát triển pipeline, làm website/dashboard, nghiên cứu affiliate hoặc đăng nội dung. Báo cáo này chỉ lưu kết quả lịch sử; xem [danh mục phim và quyền Phase 2.1](phase_2_1_source_catalog.md) và [trạng thái hiện tại](../PROJECT_STATUS.md).

**Ngày:** 14-12-2026 (Asia/Bangkok)  
**Trạng thái:** nghiên cứu, pipeline local, metrics tracker và pilot gốc đã hoàn tất; chưa có phim Trung Quốc đủ quyền để Việt hóa.

## Tóm tắt kết quả

- Nghiên cứu mẫu kênh/phim AI và cách khán giả Việt xem nội dung; xem [nghiên cứu chi tiết](../research/phase2_social_growth.md).
- Kênh YouTube Phim Zoo AI có các video tận thế/trọng sinh dài từ khoảng 1 giờ đến gần 4 giờ, với một số mẫu công khai ở mức hàng trăm nghìn view. Ví dụ: “Trọng sinh xây dựng căn cứ mạt thế” khoảng 231,6 nghìn view/2,2 nghìn like; “Mạt thế Kỷ Băng Hà” khoảng 782 nghìn view. Đây là số công khai ở thời điểm quan sát, không phải analytics nội bộ và không chứng minh quyền nguồn.
- Tuổi Trẻ mô tả phim dọc ngắn 45 giây–2 phút, thường vào thẳng mâu thuẫn, với các mô-típ bị phản bội, trọng sinh, trả thù. Nghiên cứu được bài dẫn cho thấy cliffhanger cần đi cùng payoff cảm xúc, không nên chỉ cắt ngang để câu tập sau.
- Chưa tìm được phim Trung Quốc miễn phí có văn bản cho phép tái phân phối ở Việt Nam bằng tiếng Việt, bao gồm download hợp pháp, dịch, phụ đề, lồng tiếng, chỉnh sửa, phát hành công khai và kiếm tiền. Không tải, lồng tiếng, dựng hoặc đăng footage.
- Đã tạo pipeline Python rights-gated, bộ theo dõi metrics, brand kit “Ngày Tái Sinh”, logo/banner SVG và kịch bản/caption teaser nguyên bản. FFmpeg/FFprobe 9.1, Python dependencies và VieNeu model đã được cài/tải local.
- Đã dựng video pilot motion-comic nguyên bản 32,32 giây, dọc 720×1280/20 fps, bằng 8 khung hình tự vẽ, TTS preset “Ngọc Linh” và FFmpeg. Phụ đề tiếng Việt là tệp SRT sidecar, chưa burn-in vào MP4. Video/caption/manifest ở `local/drafts/`; không dùng footage hoặc audio bên ngoài, chưa đăng công khai.
- Không tạo tài khoản hay đăng nội dung công khai.

## 1. Kênh, định dạng và cách kể

### Benchmark công khai

1. **Phim Zoo AI** mô tả mình làm phim tận thế, zombie, trọng sinh và sinh tồn. Trang kênh hiển thị khoảng 20,3 nghìn người theo dõi, 39 video. Một bản “Trọng sinh xây dựng căn cứ mạt thế” dài gần 3 giờ đạt khoảng 231,6 nghìn view và 2,2 nghìn like; “Mạt thế Kỷ Băng Hà” dài gần 4 giờ khoảng 782 nghìn view; “Xe tải hạng nặng ngày tận thế” khoảng 872 nghìn view. Những ví dụ này cho thấy nội dung dài có nhu cầu trên YouTube, không suy ra cùng định dạng sẽ chạy tốt trên Reels/TikTok/Shorts.
2. **Phim Cuon AI** là kênh nhỏ hơn, page crawl cho khoảng 213 người theo dõi/43 video. Các video gần đây dài 30 phút đến hơn 2 giờ có từ vài chục tới vài trăm view trong những ngày đầu. Điều này cho thấy kết quả giữa kênh và video dao động lớn; không có căn cứ rằng đăng dày tự nó làm view tăng.
3. **“Zombie Scavenger”** của nhà sáng tạo Trung Quốc dài 3 phút 34 giây và được báo Việt Nam ghi nhận đạt hàng chục triệu view trên mạng xã hội quốc tế trong đợt lan truyền. Đây là ví dụ về phim ngắn hậu tận thế cinematic; không tìm được quyền tái phân phối.

### Format thử nghiệm đề xuất

- Video khám phá dọc 45–90 giây, đăng 3 tập/tuần trong 2 tuần để lấy baseline; đây là giả thuyết thử nghiệm, không phải nhịp tối ưu đã chứng minh.
- Mở thẳng vào nguy cơ/đảo chiều trong 1–2 giây. Nêu stake trong 5–8 giây; cho nhân vật một quyết định có hậu quả; tạo payoff nhỏ trước nút thắt tiếp.
- Dùng giọng Việt rõ, một giọng nhất quán cho narration, cảm xúc vừa phải. Chọn voice hợp pháp, không clone người thật. Subtitle lớn, tương phản, tối đa 2 dòng.
- Theo dõi riêng 24 giờ, 72 giờ và 7 ngày. So sánh retention/completion, lượt chia sẻ/bình luận và followers trên 1.000 view — không chỉ view thô.
- Phân phối dự kiến: TikTok, Reels, YouTube Shorts. Bản dài 20–60 phút hoặc tổng hợp nhiều giờ chỉ nên cân nhắc cho YouTube sau khi có retention và rights; không tái sử dụng video của kênh benchmark.

## 2. Nguồn phim và quyền

**Chưa có candidate dùng được.** Kho phim miễn phí để xem, YouTube embeds, phụ đề/vietsub của bên thứ ba, hoặc dấu “AI” không cấp quyền tải, dịch, sửa, lồng tiếng, đăng lại hay kiếm tiền.

Nguồn chính thức rà soát:

- Douyin Group Short Drama Copyright Center mô tả dịch vụ hợp tác nội dung cho người đăng ký/đối tác; quyền chức năng phụ thuộc xác minh, hồ sơ và duyệt. Điều khoản yêu cầu người dùng tự clearance quyền cho nội dung. [User agreement](https://lf3-cdn-tos.draftstatic.com/obj/ies-hotsoon-draft/playlet-copyright/user_agreement.html).
- iQIYI có quy trình gửi project/samples để trao đổi hợp tác nội dung; không có kho public miễn phí kèm quyền dịch/phân phối Việt Nam. [Content cooperation](https://www.iqiyi.com/common/dsphz.html).
- Tuyên bố chống sao chép/phát tán micro-drama chưa cấp phép và hướng dẫn của cơ quan công tố nhấn mạnh quyền tác giả vẫn áp dụng cho tác phẩm AI. [CN Streaming Association](https://www.cnsa.cn/art/2024/10/13/art_1957_45701.html), [Supreme People’s Procuratorate](https://www.spp.gov.cn/spp/zdgz/202605/t20260509_727052.shtml).

Trước khi lấy video, cần giấy phép đúng title/asset và xác minh chủ sở hữu/chuỗi quyền, VN, tiếng Việt, kênh, thời hạn, download hợp pháp, quyền dịch/phụ đề/lồng tiếng/chỉnh sửa, phân phối công khai, quyền kiếm tiền nếu dùng, quyền với audio/music, Content ID và credit. **Không đăng ký, liên hệ, chấp nhận hợp đồng hoặc tải video thay người dùng.**

## 3. Pipeline và công cụ

Đã thêm [scripts/phase2_pipeline.py](../scripts/phase2_pipeline.py). Luồng:

```mermaid
flowchart LR
  A[Khám phá nguồn] --> B[License gate]
  B --> C[Người dùng lấy asset chính thức]
  C --> D[Xác minh SHA-256]
  D --> E[faster-whisper ASR]
  E --> F[Codex dịch JSON trong workspace]
  F --> G[Subtitles SRT]
  G --> H[VieNeu TTS local]
  H --> I[FFmpeg preview 9:16]
  I --> J[Người dùng xem và duyệt]
  J --> K[Gói đăng thủ công]
  K --> L[Nhập metrics native thủ công]
```

Các chốt: manifest ban đầu đều `false`; quyền phải qua checklist title/chủ quyền/VN/tiếng Việt/platform/expiry/permissions; asset phải khớp SHA-256; transcript/translation/TTS được gắn hash; source audio và music được thay, không đưa sang draft; tiếng Việt dài đè vào lời sau sẽ làm render dừng; preview phải được xem và approve theo hash. Không có downloader, API LLM/TTS trả phí, đăng tự động, mua tương tác hay lưu metrics vào Git.

**Công cụ đã chọn:** faster-whisper 1.2.1 (MIT); VieNeu-TTS 3.8.7 cho v3 local (repo/model Apache-2.0; model card khẳng định quyền thương mại của giọng preset, giữ attribution); FFmpeg/FFprobe build từ trang FFmpeg liên kết; Codex dịch/biên tập JSON. Không dùng ZeroTTS preset trong video phát hành vì model card ghi chỉ dùng cho demo/evaluation.

FFmpeg/FFprobe đã cài trong `tools/ffmpeg/` và phiên bản/checksum được xác minh với upstream; dependencies nằm trong `.venv/`. Pilot đã chạy qua VieNeu/FFmpeg. Pipeline source chưa chạy trên phim vì chưa có quyền; không chạy test suite.

## 4. Bộ nhận diện và video đầu tiên

- Tên đề xuất: **Ngày Tái Sinh**; tagline: **Sống lại một lần — lật ngược số phận.** Chưa kiểm tra tên/handle/trademark và chưa tạo account.
- Đã soạn [channel kit](../brand/channel_kit.md), [logo SVG](../brand/logo.svg), [banner SVG](../brand/banner.svg), mô tả, nội dung ghim, caption, hashtags và lịch thử nghiệm.
- Pilot video: `local/drafts/ten_phut_truoc_ngay_zero.mp4`; caption, manifest và SRT nằm cạnh video. Bản 32,32 giây, định dạng 9:16, 720×1280/20 fps; cần human review, chưa đăng. Burn-in phụ đề chưa làm do bộ lọc libass quá chậm trên CPU; có thể burn sau bằng trình dựng hoặc render riêng.
- Không tự đăng công khai; chưa tạo kênh.

## 5. Theo dõi tăng trưởng

Lệnh `metrics add/report` lưu CSV trong `local/metrics/social_metrics.csv` (được Git ignore). Các cột gồm views, likes, comments, shares, watch minutes, average view duration, completion, profile visits, link clicks, follower total/gained, nguồn analytics và ghi chú. Báo cáo tổng hợp delta views, engagement theo view và delta followers. Chỉ nhập số liệu từ dashboard/API chính thức của tài khoản do người dùng sở hữu; hiện dùng nhập tay để không cần token/API.

## Tệp cập nhật

- [PROJECT_STATUS.md](../PROJECT_STATUS.md)
- [ROADMAP.md](../ROADMAP.md)
- [Nghiên cứu Phase 2](../research/phase2_social_growth.md)
- [Brand kit](../brand/channel_kit.md)
- [Pipeline](../scripts/phase2_pipeline.py)
- Script tạo pilot đã được gỡ sau khi chủ dự án từ chối; xem ghi chú lịch sử ở đầu báo cáo này.
- [Hướng dẫn chạy](../automation/README.md)
