#!/usr/bin/env python3
"""Create a rights-clean original Vietnamese motion-comic pilot with local TTS."""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import textwrap
import wave
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "local" / "original_pilot" / "assets"
OUTPUT = ROOT / "local" / "drafts" / "ten_phut_truoc_ngay_zero.mp4"
WIDTH, HEIGHT, FPS = 1080, 1920, 30
VOICE = "Ngọc Linh"

LINES = [
    "Ngày tận thế còn đúng mười phút. Và tin nhắn vừa tới... từ chính tôi.",
    "Lần trước, tôi chết sau khi cánh cửa hầm đóng sập.",
    "Người giữ chìa khóa khi ấy là Khải, người tôi tin nhất.",
    "Quy tắc hệ thống: Cứu kẻ phản bội. Thưởng: một mạng sống.",
    "Nếu tôi bỏ mặc anh ta, tôi sống. Nếu mở cửa, thành phố có thể nuốt chửng chúng tôi lần nữa.",
    "Tiếng đập cửa vang lên. Tôi mở ra... một đứa bé đang ôm chiếc chìa khóa của Khải.",
    "Điện thoại rung: Khải không ở ngoài cửa. Anh ta đang ở trong hầm.",
    "Tập tiếp: Ai gửi tin nhắn từ ngày mai?",
]

SCENES = [
    ("10:00", "NGÀY ZERO", "Màn hình đếm ngược vừa bật. Thành phố chỉ còn mười phút."),
    ("LẦN 2", "CĂN HẦM ĐÓNG SẬP", "Lần trước, Linh chết sau cánh cửa trú ẩn."),
    ("TIN NHẮN", "ĐỪNG MỞ CỬA CHO KHẢI", "Cái tên cô tin nhất cũng là cái tên cuối cùng cô nhớ."),
    ("HỆ THỐNG", "CỨU KẺ PHẢN BỘI", "Phần thưởng: một mạng sống. Thời hạn: 10 phút."),
    ("LỰA CHỌN", "MỞ CỬA / SỐNG SÓT", "Tiếng gõ cửa vang lên sau hành lang đỏ rực."),
    ("NGOÀI CỬA", "MỘT ĐỨA TRẺ", "Chiếc chìa khóa Khải giữ lần trước đang nằm trong tay nó."),
    ("CẢNH BÁO", "KHẢI ĐANG Ở TRONG HẦM", "Tin nhắn mới đến từ chính số điện thoại của Linh."),
    ("NGÀY TÁI SINH", "AI GỬI TIN NHẮN TỪ NGÀY MAI?", "Một câu chuyện nguyên bản. Dựng dạng motion comic."),
]


def find_tool(name: str) -> str:
    local = ROOT / "tools" / "ffmpeg" / f"{name}.exe"
    if local.is_file():
        return str(local)
    raise RuntimeError(f"Chưa tìm thấy {name}.exe trong tools/ffmpeg/.")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf")
    if not path.is_file():
        path = Path("C:/Windows/Fonts/segoeui.ttf")
    return ImageFont.truetype(str(path), size)


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    value = hex_color.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha)


def wrapped(draw: ImageDraw.ImageDraw, value: str, face: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words = value.split()
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=face)[2] <= width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def center_text(draw: ImageDraw.ImageDraw, center: tuple[int, int], value: str,
                face: ImageFont.FreeTypeFont, fill, max_width: int, line_gap: int = 16) -> None:
    rows = wrapped(draw, value, face, max_width)
    heights = [draw.textbbox((0, 0), row, font=face)[3] for row in rows]
    y = center[1] - (sum(heights) + line_gap * (len(rows) - 1)) // 2
    for row, height in zip(rows, heights):
        bounds = draw.textbbox((0, 0), row, font=face)
        draw.text((center[0] - (bounds[2] - bounds[0]) // 2, y), row, font=face, fill=fill)
        y += height + line_gap


def draw_background(index: int) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    top = (18, 19, 31)
    horizon = (115, 36, 48)
    ground = (16, 18, 28)
    horizon_y = int(HEIGHT * 0.55)
    for y in range(HEIGHT):
        if y < horizon_y:
            ratio = y / horizon_y
            color = tuple(round(top[i] * (1 - ratio) + horizon[i] * ratio) for i in range(3))
        else:
            ratio = (y - horizon_y) / (HEIGHT - horizon_y)
            color = tuple(round(horizon[i] * (1 - ratio) + ground[i] * ratio) for i in range(3))
        for x in range(WIDTH):
            pixels[x, y] = color
    draw = ImageDraw.Draw(image, "RGBA")
    rng = random.Random(304 + index)
    # Dust, sparks and a low red sun are original vector-like scene elements.
    for _ in range(90):
        x = rng.randint(0, WIDTH)
        y = rng.randint(80, horizon_y + 160)
        radius = rng.choice((1, 2, 3, 4))
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(255, 181, 98, rng.randint(25, 110)))
    draw.ellipse((350, 650, 730, 1030), fill=(240, 90, 71, 38))
    draw.ellipse((420, 720, 660, 960), fill=(243, 181, 98, 215))
    # City silhouette with windows. No photo or third-party image is used.
    x = -15
    while x < WIDTH:
        w = rng.randint(76, 174)
        h = rng.randint(180, 450)
        y = horizon_y + 80 - h
        shade = rng.randint(13, 28)
        draw.rectangle((x, y, x + w, HEIGHT), fill=(shade, shade + 1, shade + 15, 255))
        for wx in range(x + 16, x + w - 10, 29):
            for wy in range(y + 30, HEIGHT - 80, 43):
                if rng.random() < 0.28:
                    draw.rectangle((wx, wy, wx + 9, wy + 14), fill=(243, 181, 98, rng.randint(90, 180)))
        x += w - rng.randint(8, 24)
    draw.polygon([(0, 1360), (240, 1280), (400, 1370), (640, 1260), (850, 1360), (1080, 1290), (1080, 1920), (0, 1920)], fill=(12, 14, 22, 255))
    # A small lone survivor silhouette anchors the repeated setting.
    cx = 540
    draw.ellipse((cx - 44, 1198, cx + 44, 1287), fill=(9, 10, 16, 255))
    draw.polygon([(cx - 88, 1285), (cx + 80, 1285), (cx + 136, 1595), (cx - 130, 1595)], fill=(9, 10, 16, 255))
    draw.polygon([(cx - 125, 1530), (cx - 20, 1520), (cx - 54, 1850), (cx - 136, 1850)], fill=(9, 10, 16, 255))
    draw.polygon([(cx + 14, 1520), (cx + 120, 1530), (cx + 148, 1850), (cx + 72, 1850)], fill=(9, 10, 16, 255))
    draw.polygon([(cx - 80, 1310), (cx - 150, 1490), (cx - 75, 1510), (cx + 5, 1360)], fill=(9, 10, 16, 255))
    draw.polygon([(cx + 65, 1310), (cx + 155, 1435), (cx + 98, 1490), (cx + 4, 1370)], fill=(9, 10, 16, 255))
    # Vignette, mild enough to leave text legible.
    shade = Image.new("L", (WIDTH, HEIGHT), 0)
    sd = ImageDraw.Draw(shade)
    sd.ellipse((-180, -120, WIDTH + 180, HEIGHT + 240), fill=150)
    alpha = Image.eval(shade, lambda value: 110 - int(value * 0.25))
    overlay = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    image = Image.composite(overlay, image, alpha)
    return image


def draw_scene(index: int, tag: str, headline: str, caption: str, path: Path) -> None:
    image = draw_background(index)
    draw = ImageDraw.Draw(image, "RGBA")
    # Top series label and episode marker.
    draw.rounded_rectangle((64, 64, 1016, 148), radius=26, fill=(13, 15, 24, 185), outline=(244, 242, 238, 55), width=2)
    draw.text((96, 86), "NGÀY TÁI SINH", font=font(35, True), fill=(244, 242, 238, 255))
    draw.text((850, 92), f"TẬP 01 · 0{index + 1}", font=font(22, True), fill=(243, 181, 98, 255))

    # Scene-specific practical prop.
    if index in (0, 2, 3, 6):
        draw.rounded_rectangle((278, 335, 802, 905), radius=58, fill=(8, 10, 17, 242), outline=(244, 242, 238, 90), width=5)
        draw.rounded_rectangle((306, 370, 774, 852), radius=36, fill=(20, 23, 35, 255))
        draw.ellipse((520, 827, 560, 867), fill=(244, 242, 238, 110))
    elif index == 4:
        # Apartment door and the red light leaking through its seam.
        draw.rounded_rectangle((252, 470, 830, 1440), radius=18, fill=(21, 22, 31, 255), outline=(243, 181, 98, 150), width=8)
        draw.line((542, 486, 542, 1425), fill=(242, 73, 67, 230), width=7)
        draw.ellipse((758, 930, 800, 972), fill=(243, 181, 98, 255))
        draw.polygon([(530, 930), (1000, 780), (1000, 1230), (530, 1130)], fill=(240, 90, 71, 38))
    elif index == 5:
        # Child silhouette, clearly fictional and non-identifiable.
        draw.ellipse((430, 1130, 650, 1360), fill=(9, 10, 16, 255))
        draw.rounded_rectangle((390, 1330, 690, 1680), radius=92, fill=(9, 10, 16, 255))
        draw.rounded_rectangle((408, 1415, 672, 1520), radius=36, fill=(240, 90, 71, 190))

    if index == 0:
        center_text(draw, (540, 560), "10:00", font(118, True), (240, 90, 71, 255), 430)
        center_text(draw, (540, 730), "TIN NHẮN MỚI", font(31, True), (244, 242, 238, 220), 430)
    elif index == 2:
        center_text(draw, (540, 540), "Linh, đừng mở cửa cho Khải.", font(48, True), (244, 242, 238, 255), 390)
        draw.rounded_rectangle((345, 694, 735, 766), radius=24, fill=(240, 90, 71, 235))
        center_text(draw, (540, 730), "NGƯỜI GỬI: LINH", font(24, True), (255, 255, 255, 255), 340)
    elif index == 3:
        draw.rounded_rectangle((142, 715, 938, 1110), radius=34, fill=(13, 15, 24, 229), outline=(240, 90, 71, 210), width=4)
        center_text(draw, (540, 788), "NHIỆM VỤ KHẨN CẤP", font(30, True), (243, 181, 98, 255), 720)
        center_text(draw, (540, 900), "CỨU KẺ PHẢN BỘI", font(53, True), (244, 242, 238, 255), 720)
        center_text(draw, (540, 1030), "THƯỞNG: MỘT MẠNG SỐNG", font(28, True), (240, 90, 71, 255), 720)
    elif index == 6:
        center_text(draw, (540, 520), "KHẢI ĐANG Ở TRONG HẦM", font(43, True), (240, 90, 71, 255), 410)
        center_text(draw, (540, 690), "tin nhắn · vừa nhận", font(24), (244, 242, 238, 210), 410)
    elif index == 7:
        # Brand card keeps the ending legible.
        draw.rounded_rectangle((100, 640, 980, 1160), radius=38, fill=(12, 14, 22, 217), outline=(243, 181, 98, 135), width=3)
        center_text(draw, (540, 780), "NGÀY TÁI SINH", font(62, True), (244, 242, 238, 255), 780)
        center_text(draw, (540, 940), "SỐNG LẠI · LẬT NGƯỢC", font(27, True), (243, 181, 98, 255), 740)

    # Bottom chapter card.
    draw.rounded_rectangle((58, 1500, 1022, 1846), radius=32, fill=(10, 12, 20, 224), outline=(244, 242, 238, 48), width=2)
    draw.text((100, 1540), tag, font=font(27, True), fill=(243, 181, 98, 255))
    headline_font = font(52 if len(headline) < 25 else 43, True)
    center_text(draw, (540, 1664), headline, headline_font, (244, 242, 238, 255), 850, line_gap=10)
    caption_font = font(26)
    center_text(draw, (540, 1770), caption, caption_font, (224, 222, 223, 255), 850, line_gap=6)
    # Thin progress bar.
    draw.rounded_rectangle((70, 1880, 1010, 1892), radius=6, fill=(244, 242, 238, 55))
    draw.rounded_rectangle((70, 1880, 70 + int(940 * (index + 1) / len(SCENES)), 1892), radius=6, fill=(240, 90, 71, 255))
    image.save(path, format="PNG", optimize=True)


def timestamp(seconds: float) -> str:
    millis = max(0, round(seconds * 1000))
    hours, remainder = divmod(millis, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole, ms = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole:02},{ms:03}"


def probe_wav(path: Path) -> tuple[float, tuple[int, int, int, int, str]]:
    with wave.open(str(path), "rb") as file:
        params = file.getparams()
        duration = file.getnframes() / params.framerate
    return duration, params


def command_run(args: argparse.Namespace) -> None:
    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")
    final = Path(args.output).expanduser().resolve() if args.output else OUTPUT
    if final.exists() and not args.overwrite:
        raise RuntimeError(f"Đã có video {final}; dùng --overwrite nếu muốn tạo lại.")
    final.parent.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    try:
        from vieneu import Vieneu
    except ImportError as exc:
        raise RuntimeError("Cài requirements-phase2.txt trước.") from exc
    tts = Vieneu(backend="onnx")
    listed_voices = tts.list_preset_voices()
    voice_lookup = {voice_id: voice_id for _, voice_id in listed_voices}
    voice_lookup.update({label: voice_id for label, voice_id in listed_voices})
    voice_id = voice_lookup.get(args.voice)
    if voice_id is None:
        available = ", ".join(sorted(voice_lookup))
        raise RuntimeError(f"Không tìm thấy voice '{args.voice}'. Voice hiện có: {available}")

    audio_rows = []
    for i, line in enumerate(LINES, start=1):
        audio_path = ASSETS / f"voice_{i:02}.wav"
        if audio_path.exists() and not args.overwrite:
            raise RuntimeError(f"Đã có asset {audio_path}; dùng --overwrite để tạo lại.")
        audio = tts.infer(line, voice=voice_id)
        tts.save(audio, str(audio_path))
        duration, _ = probe_wav(audio_path)
        audio_rows.append({"id": i, "text": line, "file": str(audio_path), "duration_sec": duration})
        print(f"TTS {i}/{len(LINES)}: {duration:.2f}s")

    starts = []
    cursor = 0.25
    subtitle_blocks = []
    for row in audio_rows:
        row["start_sec"] = cursor
        row["end_sec"] = cursor + row["duration_sec"]
        starts.append(cursor)
        subtitle_blocks.append(
            f"{row['id']}\n{timestamp(row['start_sec'])} --> {timestamp(row['end_sec'])}\n{row['text']}"
        )
        cursor = row["end_sec"] + 0.42
    srt_path = ASSETS / "captions_vi.srt"
    srt_path.write_text("\n\n".join(subtitle_blocks) + "\n", encoding="utf-8-sig")

    # Make original illustrated panels; all shapes and typography are drawn here.
    scene_paths = []
    scene_durations = []
    for index, (tag, headline, caption) in enumerate(SCENES):
        frame = ASSETS / f"scene_{index + 1:02}.png"
        draw_scene(index, tag, headline, caption, frame)
        scene_paths.append(frame)
        if index < len(audio_rows):
            scene_durations.append(audio_rows[index]["duration_sec"] + 0.42)
        else:
            scene_durations.append(2.2)

    segment_videos = []
    for index, (frame, duration) in enumerate(zip(scene_paths, scene_durations), start=1):
        clip = ASSETS / f"scene_{index:02}.mp4"
        if clip.exists() and not args.overwrite:
            raise RuntimeError(f"Đã có {clip}; dùng --overwrite để tạo lại.")
        fade_out_start = max(0.2, duration - 0.25)
        filters = (
            "zoompan=z='min(zoom+0.00035,1.055)':d=1:s=1080x1920:fps=30,"
            "fade=t=in:st=0:d=0.2,"
            f"fade=t=out:st={fade_out_start:.3f}:d=0.2,format=yuv420p"
        )
        subprocess.run([
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", str(FPS),
            "-i", str(frame), "-t", f"{duration:.3f}", "-vf", filters, "-an", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", str(clip),
        ], check=True)
        segment_videos.append(clip)
        print(f"Khung hình {index}/{len(scene_paths)} đã dựng.")

    concat_path = ASSETS / "video_concat.txt"
    concat_path.write_text("\n".join(f"file '{str(path).replace(chr(39), chr(39)+chr(92)+chr(39)+chr(39))}'" for path in segment_videos) + "\n", encoding="utf-8")
    silent_video = ASSETS / "silent_concat.mp4"
    subprocess.run([
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_path),
        "-c", "copy", "-movflags", "+faststart", str(silent_video),
    ], check=True)

    total_duration = sum(scene_durations)
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(silent_video)]
    for row in audio_rows:
        cmd += ["-i", row["file"]]
    audio_filters = []
    voice_labels = []
    for index, row in enumerate(audio_rows):
        label = f"v{index}"
        delay = round(float(row["start_sec"]) * 1000)
        audio_filters.append(f"[{index + 1}:a]adelay=delays={delay}:all=1[{label}]")
        voice_labels.append(f"[{label}]")
    audio_filters.append(
        "".join(voice_labels)
        + f"amix=inputs={len(voice_labels)}:duration=longest:normalize=0,"
        f"alimiter=limit=0.95,apad=whole_dur={total_duration:.3f}[voice]"
    )
    # Keep the synchronized SRT as a sidecar. Burn-in via libass is very slow
    # on CPU-only renders; the designed panels already carry the story beats.
    video_filter = "fps=20,scale=720:1280:flags=fast_bilinear"
    final_tmp = final.with_name(final.stem + ".rendering.mp4")
    if final_tmp.exists():
        final_tmp.unlink()
    cmd += [
        "-filter_complex", ";".join(audio_filters), "-vf", video_filter,
        "-map", "0:v:0", "-map", "[voice]", "-t", f"{total_duration:.3f}",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final_tmp),
    ]
    subprocess.run(cmd, check=True)
    final_tmp.replace(final)

    caption = (
        "Linh tỉnh dậy đúng mười phút trước ngày tận thế. Hệ thống chỉ hiện một nhiệm vụ: "
        "cứu người đã khóa cửa hầm trú ẩn lần trước. Bạn sẽ làm gì?\n\n"
        "Truyện hư cấu nguyên bản, dựng dạng motion comic; giọng đọc được tổng hợp bằng AI.\n"
        "#NgayTaiSinh #PhimAI #TanThe #TrongSinh #HeThong #SinhTon"
    )
    (final.parent / "ten_phut_truoc_ngay_zero_caption.md").write_text(
        "# Caption bản nháp — chưa đăng\n\n" + caption + "\n", encoding="utf-8"
    )
    write_manifest = {
        "title": "10 phút trước ngày Zero — Tập 01",
        "format": "original motion comic, vertical 9:16",
        "resolution": "720x1280",
        "frame_rate": 20,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "voice": args.voice,
        "visuals": "procedural vector-like illustrations made with Pillow; no external footage or photos",
        "audio": "local VieNeu-TTS v3 preset voice; no source audio or external music",
        "subtitles": str(srt_path),
        "subtitle_format": "Vietnamese SRT sidecar; not burned into the MP4",
        "video": str(final),
        "video_duration_sec": total_duration,
        "segments": audio_rows,
        "publication_status": "local draft; not published",
    }
    (final.parent / "ten_phut_truoc_ngay_zero_manifest.json").write_text(
        json.dumps(write_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Pilot gốc đã tạo: {final}")
    print(f"Thời lượng timeline: {total_duration:.1f}s; caption/manifest nằm cạnh video.")
    print("Đây là bản nháp local; chưa được đăng.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", default=VOICE)
    parser.add_argument("--output")
    parser.add_argument("--overwrite", action="store_true")
    parser.set_defaults(func=command_run)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        args.func(args)
        return 0
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Không tạo được pilot: {exc}", file=__import__("sys").stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
