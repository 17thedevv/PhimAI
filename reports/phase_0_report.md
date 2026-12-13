# Báo cáo Phase 0 — AI Drama Distribution

**Ngày kiểm tra:** 14-12-2026 (Asia/Bangkok)  
**Trạng thái:** Hoàn thành.

## Tóm tắt kết quả

Không tìm thấy bằng chứng đủ để nhận một phim toàn tập Trung Quốc, dịch/lồng tiếng rồi phát hành thương mại trên website riêng tại Việt Nam mà không trả phí. Các trang hợp tác B2B nêu cấp phép theo từng phim hoặc đàm phán hợp đồng; các chương trình affiliate chỉ cho phép dùng clip được giao/cấp phép và link riêng.

Hai cơ hội đáng kiểm tra tiếp:

1. **Dreagen:** tự công bố creator promotion miễn phí, không cần cọc; đưa clip và mã/link cho Facebook, Instagram, TikTok, YouTube. Ngoài Trung Quốc trả USD (Payoneer được nêu làm ví dụ). Ngưỡng rút, tài khoản Việt Nam, catalog/clip tiếng Việt và bằng chứng thanh toán độc lập chưa xác minh.
2. **Ecomobi Passio:** trang campaign tự công bố base commission 30% trên nạp tiền hợp lệ, GEO toàn cầu và trả vào Passio tháng tiếp theo. Trang cho phép dùng footage tập miễn phí nhưng cấm tập trả phí. Cần xác nhận Vietnam GEO, duyệt tài khoản và ngưỡng rút hiện hành; tài liệu payout công khai tìm được có dấu hiệu cũ.

**Chưa thể cam kết khoản thu đầu tiên 10.000–20.000 VNĐ.** DramaCPS công bố ngưỡng rút 100 USD; CDRAMABOSS cần channel đạt điều kiện kiếm tiền và đơn xem trước hiện chưa kết nối; Dreagen chưa công bố ngưỡng; Ecomobi chưa xác minh điều kiện rút của campaign cụ thể. Không tìm thấy bằng chứng độc lập đủ kiểm chứng cho việc thanh toán của các chương trình phim đã xem.

## Kết quả các nền tảng ban đầu

| Nền tảng | Kết luận Phase 0 |
|---|---|
| Dreagen | Có chương trình affiliate/clip quảng bá miễn phí theo tự công bố. Không phải giấy phép phát phim toàn tập. Connector dùng OAuth; Phase 1 cần duyệt. |
| CDRAMABOSS | Công bố miễn phí nhận nội dung/kênh và chia doanh thu theo hợp đồng. Trang ghi form preview chưa kết nối backend, nên không coi là onboarding hoạt động cho tới khi được xác nhận. |
| LSNong | Có mạng lưới phân phối, cấp quyền theo tác phẩm/kênh/thời hạn; payout và điều kiện dành cho Việt Nam đều thương lượng. |
| DramaCPS | Có affiliate CPS; tự công bố 45–65%, rút tối thiểu 100 USD từ ngày 8 và xử lý khoảng 15 ngày làm việc. Payment methods và pháp nhân chưa rõ. |
| Manju Gongchang | Có marketplace và bàn cấp phép title hoàn thiện; chi phí/phạm vi xác nhận theo quyền chủ sở hữu. Listing tận thế/trọng sinh/hệ thống thấy được là kịch bản/đề xuất, chưa phải video có license. |
| Aola | Studio có tên pháp nhân và mảng IP/AI short drama; chỉ tìm thấy đầu mối thương mại, không có affiliate hay giá/quyền mở công khai. |

## Mở rộng tìm kiếm

Đã dùng các truy vấn tiếng Trung được yêu cầu và mở Baidu, Douyin, Bilibili, các trang đối tác/công ty. Baidu/Douyin có bài hướng dẫn và video của cá nhân nêu phần trăm rất cao/“miễn phí”; không có hợp đồng nên không xác minh. Bilibili không cung cấp được trang partner chính thức trong phiên trình đọc. Danh sách 10 đầu mối mở rộng nằm tại research/chinese_market.md; đó là lead đã sàng lọc, không phải 10 offer hợp lệ. Nhiều lead cần IP/nhà sản xuất/công ty/vốn dự án.

## Quyền tác giả và nội dung

Luật Sở hữu trí tuệ Việt Nam hợp nhất 155/VBHN-VPQH năm 2025 coi dịch/chuyển thể là tác phẩm phái sinh; Điều 20 gồm quyền sao chép và truyền đạt đến công chúng qua mạng. Phải có quyền đúng lãnh thổ, tiếng Việt, kênh và cách kiếm tiền. YouTube reused-content policy độc lập với copyright: ngay cả khi có permission, clip ít biến đổi có thể không được kiếm tiền. Xem research/copyright.md.

Hiện chỉ ghi nhận một nội dung công khai trên Dreagen là ví dụ clip affiliate bằng tiếng Anh, thể loại hidden identity/billionaire; không hợp với nhóm tận thế/zombie và không cấp quyền toàn tập. Listing Manju có một kịch bản apocalypse, nhưng chưa xác minh video hoàn chỉnh/quyền nước ngoài. Xem data/video_sources.json.

## Dreagen MCP

GitHub repository là MIT. Tĩnh kiểm tra thấy connector HTTP tới mcp.dreagen.ai/mcp; README ghi OAuth 2.1 và 17 công cụ. Script cắt clip chạy Node + FFmpeg local, không thấy upload mạng. Script không kiểm tra quyền và output FFmpeg có cờ ghi đè. Endpoint được khởi tạo HTTP 200, server version mcp-20261213T140030Z-e80eb454; request tools/list trả 404, nên chưa xác nhận schema hoặc task hiện có. Không đăng nhập, cài, chạy mã hay sửa cấu hình Codex. Xem research/dreagen_mcp.md.

## Điều kiện cần xác minh trước lần đăng đầu tiên

- Tài khoản creator ở Việt Nam và người xem tại Việt Nam có hợp lệ cho campaign cụ thể không.
- Có phim/clip đúng sở thích và tiếng Việt không; asset nào được đăng, được sửa/biên tập tới mức nào.
- Thanh toán qua Payoneer/ngân hàng Việt Nam, ngưỡng tối thiểu, phí, lịch và KYC.
- Bằng chứng đo lường/đối soát và cách xử lý refund/fraud/chargeback.
- Nhãn quảng cáo/nội dung AI, kênh được phép và các từ/cảnh phải tránh.

## Việc người dùng cần quyết định

1. Nếu muốn tiếp tục Phase 1, duyệt việc tích hợp MCP Dreagen. Sau đó người dùng tự đăng nhập trên website bằng trình duyệt; không chia sẻ mật khẩu hoặc mã.
2. Cho biết kênh mạng xã hội hiện có và khán giả tiếng Việt hay tiếng Anh để xác định GEO phù hợp. Không cần xây website lúc này.
3. Chỉ trước khi đăng: duyệt title, clip, caption, disclosure, liên kết và quyền task cụ thể.
4. Nếu muốn phát hành toàn tập trên website riêng, yêu cầu nhà cung cấp gửi hợp đồng mẫu/licensing scope; chưa tải video trước khi quyền được xác nhận.

## Nguồn trọng yếu

- [Dreagen FAQ](https://dreagen.ai/en/faq/), [Dreagen creator guide](https://dreagen.ai/en/creators/), [Dreagen About](https://dreagen.ai/en/about/), [repository](https://github.com/dreagen-ai/dreagen-short-drama-toolkit).
- [CDRAMABOSS](https://cdramaboss.com/), [LSNong](https://www.lsnong.com/distribute.html), [DramaCPS terms](https://dramacps.com/terms), [Manju licensing](https://manjugongchang.com/distribution), [Aola](https://www.aolacg.com/).
- [Ecomobi short-drama campaign](https://ecomobi.com/short-drama-affiliate-program/), [ReelShort RS Boost](https://cps.reelshort.com/), [Awin ReelShort US](https://ui.awin.com/merchant-profile/130213).
- [Luật SHTT hợp nhất 2025](https://thuvienphapluat.vn/van-ban/So-huu-tri-tue/Van-ban-hop-nhat-155-VBHN-VPQH-2025-Luat-So-huu-tri-tue-672556.aspx), [YouTube monetization policy](https://support.google.com/youtube/answer/1311392).

## Cập nhật Phase 1 — MCP và affiliate

Kiểm tra lại Dreagen ngày 14-12-2026 bằng đúng chuỗi Streamable HTTP, session ID và MCP-Protocol-Version cho kết quả tools/list HTTP 200; lỗi 404 ban đầu không tái hiện. Không đủ raw log của Phase 0 để chỉ ra nguyên nhân cụ thể. Codex được cấu hình với endpoint chính thức sau khi sao lưu config; OAuth CLI báo thành công với scope chỉ đọc. Xem [research/dreagen_mcp.md](../research/dreagen_mcp.md).

Đọc catalog Dreagen chỉ thấy task DramaBox promotion CPS đang mở; GEO, rate theo task, ngưỡng rút và quyền bản địa hóa chưa rõ. Ecomobi công khai hai offer Short Drama Apps và ReelShort, đều trả theo nạp hợp lệ. Điều kiện follower có thông tin không nhất quán; threshold Passio 555.556 VND hiện có trong hướng dẫn tiếng Việt nhưng cần xác nhận trong dashboard. Xem [research/ecomobi.md](../research/ecomobi.md) và [reports/phase_1_report.md](phase_1_report.md).
