# Phase 2 pipeline — local, quyền trước

Pipeline dành cho phim đã có văn bản cấp quyền cụ thể. Nó không tải phim, không gọi API trả phí, không tự đăng bài và không lưu dữ liệu metrics trong Git. Template quyền ban đầu luôn ở trạng thái chưa xác minh.

## Cài công cụ

1. Cài FFmpeg/FFprobe từ liên kết Windows được [trang tải chính thức của FFmpeg](https://ffmpeg.org/download.html) liệt kê; thêm thư mục `bin` vào `PATH`.
2. Tạo môi trường Python và cài dependencies:

   ```powershell
   uv venv --python 3.13 .venv
   uv pip install --python .venv\Scripts\python.exe -r requirements-phase2.txt
   ```

3. faster-whisper tải model ASR khi chạy lần đầu. VieNeu-TTS v3 tải các thành phần model local khi chạy lần đầu. Hai bước chạy suy luận trên máy, không gọi dịch vụ TTS/LLM trả phí. Codex dịch và biên tập JSON trực tiếp trong workspace.

## Quy trình

### 1. Khám phá campaign/nguồn

Tham khảo [báo cáo nghiên cứu Phase 2](../reports/phase_2_report.md). Nội dung đang xem được trên YouTube hoặc trang tổng hợp không phải là license. Chỉ tiếp tục khi tìm thấy chủ sở hữu/đơn vị có quyền cấp lại và giấy phép bằng văn bản cho title cụ thể.

### 2. Rà soát quyền trước khi lấy video

```powershell
python scripts/phase2_pipeline.py init --slug ten-phim --title "Tên phim và tập"
```

Điền `local/projects/ten-phim/rights.json`, lưu bản hợp đồng/giấy phép vào `rights-evidence/`, rồi:

```powershell
python scripts/phase2_pipeline.py verify-license --project local/projects/ten-phim --platform YouTube
```

Checklist yêu cầu chủ sở hữu, bên cấp quyền và quyền cấp phép lại; nguồn chính thức; title/asset; bằng chứng bằng văn bản; Việt Nam; tiếng Việt; nền tảng; thời hạn; tải hợp pháp; dịch; phụ đề; lồng tiếng; chỉnh sửa; phân phối công khai và quyền kiếm tiền. Máy chỉ kiểm tra các trường này, không thay người dùng xác nhận chuỗi quyền.

Sau khi manifest qua bước trên, người dùng tự lấy đúng tệp qua nguồn chính thức theo điều khoản. Script không tải, giải mã, trích xuất hay vượt cơ chế bảo vệ nội dung. Tính SHA-256 của file bằng PowerShell:

```powershell
(Get-FileHash .\source.mp4 -Algorithm SHA256).Hash.ToLower()
```

Ghi hash vào `rights.json`, đặt file ở vị trí local không đưa vào Git, sau đó:

```powershell
python scripts/phase2_pipeline.py verify-asset --project local/projects/ten-phim --input local/projects/ten-phim/source.mp4 --platform YouTube
```

### 3. Nhận dạng, dịch bằng Codex, phụ đề

```powershell
python scripts/phase2_pipeline.py transcribe --project local/projects/ten-phim --input local/projects/ten-phim/source.mp4 --language zh --model small
python scripts/phase2_pipeline.py export-codex --project local/projects/ten-phim
```

Codex mở `translation_instructions.md` và `translation.json`, điền trường `vi`, giữ nguyên ID/timestamp. Người dùng duyệt bản dịch rồi:

```powershell
python scripts/phase2_pipeline.py subtitles --project local/projects/ten-phim
```

### 4. Lồng tiếng và dựng preview

```powershell
python scripts/phase2_pipeline.py tts --project local/projects/ten-phim --input local/projects/ten-phim/source.mp4 --voice "Ngọc Linh"
python scripts/phase2_pipeline.py render --project local/projects/ten-phim --input local/projects/ten-phim/source.mp4 --platform YouTube
```

Giọng gốc và nhạc gốc được thay bằng giọng mới trong preview; pipeline không tái sử dụng âm thanh nguồn. Nếu câu dịch dài hơn khoảng thời gian tới thoại tiếp theo, render dừng để biên tập rút gọn/chỉnh timestamp. Video được crop 9:16 và phụ đề đốt vào hình; kiểm tra kỹ khung hình trước khi duyệt.

### 5. Duyệt, gói đăng thủ công, theo dõi

```powershell
python scripts/phase2_pipeline.py approve --project local/projects/ten-phim
python scripts/phase2_pipeline.py publishing-bundle --project local/projects/ten-phim --title "Tiêu đề" --caption "Caption đã duyệt"
```

Chỉ lệnh approve mới ghi nhận việc người dùng đã xem hash cụ thể. `publishing-bundle` chỉ tạo bản nháp metadata; người dùng tự đăng sau khi phê duyệt riêng. Không có lệnh tự đăng.

Ghi metrics từ analytics gốc của từng nền tảng, ví dụ:

```powershell
python scripts/phase2_pipeline.py metrics add --platform YouTube --post-url https://youtu.be/ID --views 1200 --likes 48 --comments 9 --shares 4 --avg-view-sec 28 --completion-rate-pct 41 --profile-visits 90 --link-clicks 0 --followers-total 250 --followers-gained 18 --data-source "YouTube Studio"
python scripts/phase2_pipeline.py metrics report
```

CSV được lưu tại `local/metrics/social_metrics.csv` (đã loại khỏi Git). Mỗi lần nhập là snapshot; không cào nền tảng, không dùng bot và không tạo lượt xem/tương tác giả.

## Pilot nguyên bản và trạng thái

Pilot motion-comic nguyên bản được dựng bằng script riêng, không lấy footage/phim bên ngoài:

```powershell
python scripts/create_original_pilot.py
```

Đầu ra mặc định là `local/drafts/ten_phut_truoc_ngay_zero.mp4`; ghi đè rõ ràng bằng `--overwrite`. Script tạo hình bằng Pillow, tổng hợp thoại bằng VieNeu-TTS ONNX local và ghép video bằng FFmpeg. Phụ đề tiếng Việt nằm ở SRT sidecar cùng thư mục assets, chưa burn-in vào MP4. Chỉ dùng cho bản nháp; chưa đăng.

FFmpeg/FFprobe 9.1 và dependencies Phase 2 đã được cài local trong workspace; thư mục `tools/ffmpeg/`, `.venv/`, model cache và `local/` được Git ignore. Chưa có phim Trung Quốc đủ license, vì vậy chưa chạy pipeline rights-gated trên phim nguồn. Xem [research/phase2_social_growth.md](../research/phase2_social_growth.md) và [PROJECT_STATUS.md](../PROJECT_STATUS.md).
