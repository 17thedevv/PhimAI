# Báo cáo Phase 1 — Affiliate & doanh thu đầu tiên

**Ngày:** 14-12-2026 (Asia/Bangkok)  
**Trạng thái:** kiểm tra và tích hợp MCP hoàn thành; một task affiliate được tìm thấy; chưa thể đăng vì quyền media và GEO của task chưa được xác minh.

## Tóm tắt

- Dreagen MCP đã được cấu hình bằng endpoint chính thức sau khi sao lưu Codex config. OAuth CLI báo thành công với scope catalog:read, materials:read, account:read.
- Lỗi tools/list HTTP 404 từ Phase 0 không tái hiện khi dùng đúng Streamable HTTP, session ID và headers; tools/list trả HTTP 200. Không có log raw từ lần lỗi cũ nên chưa kết luận được nguyên nhân chính xác.
- MCP trả 30 tool; README plugin còn ghi 17. Thử nghiệm chỉ dùng search_plaza_tasks và get_plaza_task dạng chỉ đọc.
- Task đang mở tìm được: DramaBox drama promotion, code dbx2plz. Task trả CPS theo đơn hàng; chưa công bố GEO, rate cụ thể, threshold thanh toán hay giấy phép dịch/chỉnh sửa.
- Ecomobi công khai hai chương trình short-drama — Short Drama Apps và ReelShort — đều trả 30% trên nạp hợp lệ. Không có mức cố định theo view; không tìm thấy task Dreagen fixed-per-post/per-view phù hợp trong các từ khóa đã tra.
- Chưa đăng ký Ecomobi, nhận task, lấy phim, tạo link affiliate, dựng video hoặc đăng nội dung. Vì vậy chưa có doanh thu hoặc tracking link.
- Đã thêm pipeline Python + FFmpeg local có Rights Verification fail-closed, human approval, handoff thủ công và CSV tracking. Pipeline chưa chạy trên video.

## 1. Dreagen MCP

### Kiểm tra endpoint và cấu hình

Endpoint chính thức là [https://mcp.dreagen.ai/mcp](https://mcp.dreagen.ai/mcp), transport Streamable HTTP, OAuth 2.1 theo [repository Dreagen](https://github.com/dreagen-ai/dreagen-short-drama-toolkit). Đã kiểm tra:

| Bước | Kết quả |
|---|---|
| initialize, protocol 2024-11-05, Accept JSON + SSE | HTTP 200, server trả session ID |
| notifications/initialized, giữ session | HTTP 202 |
| tools/list, giữ session và MCP-Protocol-Version | HTTP 200, SSE |
| OAuth trong Codex CLI | Đăng nhập báo thành công với catalog:read, materials:read, account:read |
| Codex MCP config | dreagen enabled; streamable_http; URL chính thức |

Trước khi thay đổi đã sao lưu Codex config sang [config.toml.bak.phase1-20261214](C:/Users/84387/.codex/config.toml.bak.phase1-20261214) và kiểm tra hash trùng khớp. Không ghi thông tin xác thực vào repo.

Nguyên nhân 404 cũ chưa được xác định dứt điểm vì Phase 0 không lưu đầy đủ headers/session. Kiểm tra lại các yêu cầu sau initialize đã dùng cùng Mcp-Session-Id và gửi thông báo initialized; lỗi không tái hiện. Không dùng endpoint thay thế hoặc bỏ qua OAuth.

### Catalog và campaign

Tìm kiếm các từ apocalypse, reincarnation, system, revenge, survival không có task khớp. Tìm kiếm category tạo nội dung theo video, edit, view, incentive cũng không trả về task khớp.

Task [DramaBox drama promotion](https://dreagen.ai/app/plaza/dbx2plz) đang hiển thị mở, còn 1.000 suất; các kênh được nêu là TikTok, YouTube, Facebook, Instagram. Task mô tả CPS từ đơn hàng qua link/mã promo, không trả theo lượt xem. Nó không nêu:

- GEO/quốc gia publisher và người xem.
- Tỷ lệ riêng của task hoặc ngưỡng/lịch rút.
- Định nghĩa đầy đủ về đơn được tính, thời gian cookie và xử lý hoàn tiền.
- Quyền dùng video cụ thể theo VN, tiếng Việt, kênh, thời hạn; quyền dịch, phụ đề, lồng tiếng, chỉnh sửa và âm thanh.

Trang [Dreagen Commission](https://dreagen.ai/en/commission/) công bố rate tham khảo mặc định DramaBox 85% phần commission Dreagen nhận nếu tự dựng nội dung và 54% phần đó nếu dùng clip dựng sẵn. Đây không phải phần trăm trực tiếp trên khoản nạp của người xem và chưa được xác nhận là rate cuối cho dbx2plz. Rate trong Drama Picks của title cụ thể mới là căn cứ. FAQ ghi overseas payout bằng USD, có thể qua Payoneer, thường 1–2 tháng sau tháng phát sinh order; ngưỡng rút không công khai.

Dreagen nói có posting incentive cho bài đủ điều kiện với mức hiện trước khi gửi, nhưng catalog hiện tại không có task creation phù hợp hoặc mức cố định xác định.

### Quyền video

Task yêu cầu lấy promo kit trong Drama Picks sau khi chọn phim. Chưa claim task hoặc lấy asset; không có quyền cụ thể để kiểm tra. [FAQ Dreagen](https://dreagen.ai/en/faq/) nói chỉ được dùng footage do task cung cấp hoặc cấp phép. Vì vậy không tạo video với phim hiện có, không dịch/lồng tiếng/chỉnh sửa và không đăng.

## 2. Ecomobi Passio

### Đăng ký cá nhân Việt Nam

Ecomobi có trang đăng ký mở cho người dùng tự thao tác tại [account.passio.eco/register](https://account.passio.eco/register); Standard được mô tả miễn phí. Hướng dẫn tiếng Việt nêu đăng ký bằng tên/email/điện thoại, xác minh email và làm KYC CCCD + selfie theo thứ tự trang yêu cầu, liên kết kênh thật trong mục KOL/Creator rồi hoàn tất Payment Info. Không nhập giấy tờ trong chat.

Ngưỡng follower chưa rõ. Trang campaign nói publishers từ mọi quốc gia; hướng dẫn Việt Nam liệt kê 10.000 Instagram, 5.000 YouTube, 1.000 TikTok, nhưng FAQ cùng bài nói vẫn có thể tham gia dưới 10.000 follower. LinkShare không yêu cầu follower là offer khác, không chứng minh điều kiện short-drama. Cần chờ review của tài khoản/campaign.

### Campaign công khai

| Campaign | GEO | Ghi nhận | Commission và lịch |
|---|---|---|---|
| Short Drama Apps | Global; các thị trường doanh thu nổi bật gồm US, Europe, Canada, Australia, Japan, Philippines, Thailand, Malaysia | Nạp hợp lệ qua link; cookie 30 ngày; hủy/hoàn/fraud bị loại | 30%; tháng T được ghi có vào Passio ngày 15 T+1 |
| ReelShort | Global trừ China; top market không liệt kê Việt Nam | Nạp hợp lệ; last-touch | 30%; thêm 10% reward khi click-to-valid-top-up đạt 5%; ghi có ngày 25 T+1 |

Trang public chỉ nêu nhóm offer, không liệt kê tên app/tựa phim hoặc video asset cụ thể. Cần xác nhận Vietnam GEO trong dashboard trước khi nhắm người xem tại Việt Nam. Lượt xem và cài app tự thân không được trả, nên các campaign này không đáp ứng ưu tiên pay-per-view.

Ecomobi cho phép cắt, rút, sắp xếp lại, dịch, thêm phụ đề/bình luận/lồng tiếng, đổi tỷ lệ và ghép footage từ các tập miễn phí được phép. Footage tập trả phí bị cấm. Đây là phạm vi quảng bá theo campaign, không phải quyền phát toàn bộ phim. Chưa có asset nào được cấp cho tài khoản này.

### Theo dõi và API

Passio cấp link theo offer và dashboard/Report theo dõi click, nạp/đơn và commission. Điều khoản nói Ecomobi có thể đồng ý tích hợp kỹ thuật nếu creator yêu cầu, nhưng không tìm thấy tài liệu API công khai cho creator. Không tạo link trước khi account/offer được duyệt.

Ecomobi chấp nhận TikTok, Facebook, Instagram, YouTube và organic social, trong khi cấm bot/incentivized traffic và brand bidding. Với ngân sách 0, phân phối thử nghiệm phù hợp là clip dọc có phụ đề Việt trên TikTok, Reels, YouTube Shorts, dùng link riêng ở bio/description/comment ghim theo điều khoản từng offer, disclosure rõ và đo kết quả trong Passio. Đây là hướng dẫn phân phối, chưa có clip hoặc link thật.

### Thanh toán tại Việt Nam

Hướng dẫn Passio tiếng Việt nêu ngân hàng nội địa, threshold 555.556 VND, chuyển khoản ngày 10/25; yêu cầu withdraw trước 17:00 ngày 3 hoặc 18 tương ứng. Trang campaign mô tả một bước khác: commission được ghi có vào Passio ngày 15 hoặc 25 T+1. Đây là thông tin tự công bố; threshold/phí/thuế của tài khoản và campaign cần xác nhận ở Payment sau KYC.

## 3. First Revenue và nội dung đầu tiên

Hiện có hai ứng viên phim ngắn nhưng đều CPS: task DramaBox trong Dreagen và Short Drama/ReelShort trong Passio. Chưa có campaign được xác minh trả theo lượt xem hợp lệ hoặc mức cố định đủ để lập dự báo. Không tạo giao dịch/lượt xem giả.

Video quảng bá đầu tiên chưa được tạo do thiếu asset và giấy phép cụ thể. Dưới đây là cấu trúc biên tập có thể dùng sau khi được cấp quyền; đây không phải nội dung sẵn sàng đăng:

1. 0–2 giây: hook chính xác lấy từ cảnh miễn phí được cấp quyền.
2. 2–8 giây: một câu tóm tắt tình huống bằng tiếng Việt, không hé lộ thông tin sai.
3. 8–16 giây: đoạn xung đột/cliffhanger được cấp phép, phụ đề và âm thanh trong phạm vi quyền.
4. 16–20 giây: CTA có tên app, link riêng được nền tảng cấp và disclosure affiliate/branded-content theo quy định kênh.

Caption khung:

> [Câu hook trung thực về cảnh được cấp phép]. [Tên nhân vật] phát hiện [mâu thuẫn chính] — xem tiếp trên [app] tại [link affiliate được cấp]. Bài có liên kết tiếp thị; tôi có thể nhận hoa hồng nếu bạn mua nội dung qua liên kết này.

Chưa điền title, plot, video, link hoặc disclosure của campaign cụ thể. Không đăng bản khung này.

## 4. Automation

Đã thêm:

- scripts/phase1_pipeline.py — đọc campaign record, kiểm tra rights manifest, dựng preview bằng FFmpeg, yêu cầu người dùng gõ APPROVE cho đúng hash, tạo handoff đăng thủ công và ghi revenue CSV ngoài repo.
- data/campaigns/dreagen_dbx2plz.json — dữ liệu task nhìn thấy tại thời điểm truy vấn.
- data/rights/dbx2plz.rights.template.json — template cố ý chưa xác minh; pipeline phải chặn.
- automation/README.md — quy trình và lệnh sử dụng.

Pipeline không tải video, không gọi API trả phí, không tạo link và không đăng bài. Chưa xử lý media vì quyền chưa đủ. Không chạy tests; chưa có video được phép để chạy pipeline.

## 5. Definition of Done

| Hạng mục | Kết quả |
|---|---|
| Dreagen MCP test hoặc blocker | Hoàn thành: đúng endpoint và handshake; lỗi 404 cũ chưa xác định nguyên nhân nhưng không tái hiện |
| Ecomobi onboarding | Hoàn thành phần nghiên cứu; người dùng cần tự đăng ký/duyệt kênh |
| Một campaign | Có task DramaBox mở và hai campaign Ecomobi public; eligibility/GEO và quyền cụ thể chưa đủ để claim |
| Thanh toán ở Việt Nam | Có hướng dẫn Passio về ngân hàng/threshold; cần xác nhận dashboard. Dreagen USD/Payoneer công bố nhưng threshold chưa rõ |
| Video đầu tiên | Chưa tạo vì chưa có asset + rights cho task cụ thể |
| Repository/report | Đã cập nhật; pipeline fail-closed đã thêm |

## Bước người dùng cần làm tiếp

1. Mở [đăng ký Passio](https://account.passio.eco/register), tự tạo tài khoản và hoàn tất xác minh/email, kênh, KYC theo hướng dẫn. Chọn Standard miễn phí; không cần mua Premium.
2. Trong Campaign Directory mở Short Drama Apps và ReelShort; xác nhận account approval, Vietnam GEO, follower rule, app/title, asset và payment rules.
3. Trong Dreagen, mở [task DramaBox](https://dreagen.ai/app/plaza/dbx2plz), xem Drama Picks và điều khoản trước khi claim. Xác nhận GEO, commission rate, payout threshold và rights cho clip cụ thể. Không claim nếu còn mơ hồ về quyền.
4. Sau khi có bằng chứng quyền và video được phép, dùng pipeline local để tạo bản nháp; tự xem và approve trước khi đăng.

## Nguồn

- [Dreagen repository](https://github.com/dreagen-ai/dreagen-short-drama-toolkit), [Dreagen FAQ](https://dreagen.ai/en/faq/), [Dreagen Commission](https://dreagen.ai/en/commission/), [Dreagen task](https://dreagen.ai/app/plaza/dbx2plz).
- [Ecomobi Short Drama Affiliate](https://ecomobi.com/short-drama-affiliate-program/), [Passio hướng dẫn tiếng Việt](https://ecomobi.com/vi/kiem-tien-voi-ecomobi-social-selling-platform/), [Ecomobi withdrawal guide](https://ecomobi.com/guide/how-to-withdraw-commission/), [Terms of Use](https://ecomobi.com/terms-of-use/).
- [MCP transport](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports), [MCP authorization](https://modelcontextprotocol.io/specification/2025-03-26/basic/authorization), [Codex MCP](https://developers.openai.com/codex/mcp).
