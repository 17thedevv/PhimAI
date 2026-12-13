#!/usr/bin/env python3
"""Local, rights-gated pipeline for Vietnamese AI drama channels.

This tool never downloads media, calls a paid LLM/TTS API, or publishes posts.
The license review is a human responsibility; the tool enforces a fail-closed
checklist before it reads or processes a source video.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import wave
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "local" / "projects"
DEFAULT_METRICS = ROOT / "local" / "metrics" / "social_metrics.csv"
LOCAL_TZ = timezone(timedelta(hours=7))
REQUIRED_PERMISSIONS = (
    "download",
    "translate",
    "subtitles",
    "voiceover",
    "edit",
    "public_distribution",
    "commercial_monetization",
)
METRIC_FIELDS = (
    "recorded_on", "platform", "post_url", "views", "likes", "comments",
    "shares", "watch_minutes", "avg_view_sec", "completion_rate_pct",
    "profile_visits", "link_clicks", "followers_total", "followers_gained",
    "data_source", "notes",
)


class PipelineBlocked(Exception):
    pass


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PipelineBlocked(f"Không đọc được JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PipelineBlocked(f"Cần một JSON object: {path}")
    return value


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def project_file(project_dir: Path, name: str) -> Path:
    return project_dir / name


def project_context(project_arg: str) -> tuple[Path, dict, dict]:
    project_dir = Path(project_arg).expanduser().resolve()
    project = read_json(project_file(project_dir, "project.json"))
    rights = read_json(project_file(project_dir, "rights.json"))
    return project_dir, project, rights


def _date(value: object, label: str) -> date:
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError) as exc:
        raise PipelineBlocked(f"{label} phải có định dạng YYYY-MM-DD.") from exc


def require_https(value: str, label: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise PipelineBlocked(f"{label} phải là URL HTTPS.")
    return value


def rights_issues(
    project: dict,
    rights: dict,
    project_dir: Path,
    platform: str,
    *,
    require_asset: bool,
    source: Path | None = None,
) -> list[str]:
    issues: list[str] = []
    if rights.get("verified") is not True:
        issues.append("Chưa đánh dấu đã rà soát giấy phép bằng văn bản.")
    if not rights.get("rightsholder") or not rights.get("grantor"):
        issues.append("Thiếu chủ sở hữu quyền hoặc bên cấp quyền.")
    if rights.get("grantor_authorized_to_license") is not True:
        issues.append("Chưa xác nhận bên cấp quyền có quyền cấp phép cho nội dung này.")
    if rights.get("title") != project.get("title"):
        issues.append("Tên title trong giấy phép không khớp project.")
    if not rights.get("asset_id"):
        issues.append("Thiếu mã/tên định danh chính xác của phim hoặc tập được cấp phép.")

    source_url = rights.get("official_source_url")
    try:
        require_https(str(source_url or ""), "Nguồn chính thức")
    except PipelineBlocked as exc:
        issues.append(str(exc))

    evidence = rights.get("written_license_evidence")
    if not evidence:
        issues.append("Thiếu hợp đồng/giấy phép bằng văn bản.")
    elif isinstance(evidence, str) and evidence.startswith("https://"):
        pass
    elif isinstance(evidence, str):
        evidence_path = Path(evidence)
        if not evidence_path.is_absolute():
            evidence_path = project_dir / evidence_path
        if not evidence_path.is_file():
            issues.append("Tệp bằng chứng giấy phép không tồn tại trong project.")
    else:
        issues.append("written_license_evidence phải là URL HTTPS hoặc đường dẫn tệp.")

    if rights.get("reviewed_by") in (None, ""):
        issues.append("Thiếu người rà soát giấy phép.")
    try:
        checked = _date(rights.get("reviewed_on"), "reviewed_on")
        if checked > datetime.now(LOCAL_TZ).date():
            issues.append("reviewed_on không thể nằm trong tương lai.")
    except PipelineBlocked as exc:
        issues.append(str(exc))
    try:
        expiry = _date(rights.get("valid_until"), "valid_until")
        if expiry < datetime.now(LOCAL_TZ).date():
            issues.append("Giấy phép đã hết hạn.")
    except PipelineBlocked as exc:
        issues.append(str(exc))

    territories = {str(item).casefold() for item in rights.get("territories", [])}
    if not territories.intersection({"vn", "vietnam", "viet nam", "worldwide", "global"}):
        issues.append("Giấy phép chưa nêu Việt Nam hoặc phạm vi toàn cầu.")
    languages = {str(item).casefold() for item in rights.get("languages", [])}
    if not languages.intersection({"vi", "vietnamese", "tiếng việt", "worldwide", "all"}):
        issues.append("Giấy phép chưa nêu quyền bản địa hóa sang tiếng Việt.")
    platforms = {str(item).casefold() for item in rights.get("platforms", [])}
    if platform.casefold() not in platforms:
        issues.append(f"Giấy phép chưa nêu nền tảng {platform}.")
    permissions = rights.get("permissions", {})
    for key in REQUIRED_PERMISSIONS:
        if permissions.get(key) is not True:
            issues.append(f"Giấy phép chưa cho phép rõ: {key}.")

    if require_asset:
        expected_hash = rights.get("asset_sha256")
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
            issues.append("Giấy phép chưa gắn với SHA-256 của đúng tệp video.")
        if source is None or not source.is_file():
            issues.append("Không tìm thấy tệp video local đã được cấp phép.")
        elif expected_hash and expected_hash.casefold() != sha256(source).casefold():
            issues.append("SHA-256 của video không khớp rights.json.")
    return issues


def require_rights(project_arg: str, platform: str, *, asset: bool, source: Path | None = None):
    project_dir, project, rights = project_context(project_arg)
    if asset and source is None and project.get("source_path"):
        source = Path(project["source_path"]).expanduser().resolve()
    issues = rights_issues(project, rights, project_dir, platform, require_asset=asset, source=source)
    if issues:
        raise PipelineBlocked("Quyền chưa qua kiểm tra; không đọc/xử lý video:\n- " + "\n- ".join(issues))
    return project_dir, project, rights


def command_init(args: argparse.Namespace) -> None:
    slug = args.slug.strip().lower()
    if not args.title.strip():
        raise PipelineBlocked("title không được để trống.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,50}", slug):
        raise PipelineBlocked("slug chỉ gồm chữ thường, số và dấu gạch nối; dài 2–51 ký tự.")
    folder = PROJECTS / slug
    if folder.exists():
        raise PipelineBlocked(f"Project đã tồn tại: {folder}")
    folder.mkdir(parents=True)
    write_json(folder / "project.json", {
        "id": slug,
        "title": args.title.strip(),
        "created_at": datetime.now(LOCAL_TZ).isoformat(),
        "workflow": "rights-gated-video-localization",
    })
    write_json(folder / "rights.json", {
        "title": args.title.strip(),
        "asset_id": "",
        "asset_sha256": "",
        "rightsholder": "",
        "grantor": "",
        "grantor_authorized_to_license": False,
        "official_source_url": "",
        "written_license_evidence": "rights-evidence/license.pdf",
        "reviewed_by": "",
        "reviewed_on": "",
        "valid_until": "",
        "territories": [],
        "languages": [],
        "platforms": [],
        "permissions": {key: False for key in REQUIRED_PERMISSIONS},
        "verified": False,
        "notes": "Template chưa xác minh. Chỉ tải video qua nguồn chính thức sau khi giấy phép đã được rà soát.",
    })
    (folder / "rights-evidence").mkdir()
    print(f"Project và template quyền đã tạo: {folder}")
    print("Bước tiếp: hoàn tất rights.json, đặt văn bản cấp phép vào rights-evidence/ rồi chạy verify-license.")


def command_verify_license(args: argparse.Namespace) -> None:
    project_dir, project, rights = require_rights(args.project, args.platform, asset=False)
    print("Giấy phép đã qua các kiểm tra checklist.")
    print(f"Nguồn được ghi trong manifest: {rights['official_source_url']}")
    print("Chỉ tự lấy đúng asset qua nguồn chính thức và theo cách văn bản cho phép; script không tải video.")
    print(f"Sau khi có tệp, cập nhật asset_sha256 rồi dùng verify-asset --input <tệp> --project {project_dir}")


def command_verify_asset(args: argparse.Namespace) -> None:
    source = Path(args.input).expanduser().resolve()
    project_dir, project, rights = require_rights(args.project, args.platform, asset=True, source=source)
    project["source_path"] = str(source)
    write_json(project_file(project_dir, "project.json"), project)
    print(f"Asset khớp giấy phép: {rights['asset_id']}")
    print(f"SHA-256: {sha256(source)}")


def srt_timestamp(seconds: float) -> str:
    milliseconds = max(0, round(float(seconds) * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{millis:03}"


def write_srt(path: Path, segments: list[dict], text_key: str) -> None:
    blocks = []
    for index, segment in enumerate(segments, start=1):
        value = str(segment.get(text_key, "")).strip()
        if value:
            blocks.append(
                f"{index}\n{srt_timestamp(segment['start_sec'])} --> "
                f"{srt_timestamp(segment['end_sec'])}\n{value}"
            )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8-sig")


def command_transcribe(args: argparse.Namespace) -> None:
    source = Path(args.input).expanduser().resolve()
    project_dir, project, _ = require_rights(args.project, args.platform, asset=True, source=source)
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise PipelineBlocked("Cài dependencies bằng uv pip install -r requirements-phase2.txt") from exc
    print(f"Đang nhận dạng offline/local: {source.name}; language={args.language}, model={args.model}")
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    pieces, info = model.transcribe(
        str(source), language=args.language, beam_size=5, vad_filter=True,
        condition_on_previous_text=True,
    )
    rows = []
    for item in pieces:
        text = item.text.strip()
        if not text:
            continue
        rows.append({
            "id": len(rows) + 1,
            "start_sec": round(float(item.start), 3),
            "end_sec": round(float(item.end), 3),
            "source_text": text,
        })
    if not rows:
        raise PipelineBlocked("Whisper không trả về đoạn lời thoại nào.")
    payload = {
        "project_id": project["id"],
        "source_sha256": sha256(source),
        "language": getattr(info, "language", args.language),
        "segments": rows,
    }
    write_json(project_dir / "asr" / "source_segments.json", payload)
    write_srt(project_dir / "asr" / "source_zh.srt", rows, "source_text")
    print(f"Đã tạo {len(rows)} đoạn: {project_dir / 'asr'}")


def command_export_codex(args: argparse.Namespace) -> None:
    project_dir, project, rights = require_rights(args.project, args.platform, asset=True)
    source_path = project_dir / "asr" / "source_segments.json"
    source_data = read_json(source_path)
    if source_data.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("Transcript không khớp SHA-256 của asset được cấp phép.")
    rows = [{
        "id": item["id"],
        "start_sec": item["start_sec"],
        "end_sec": item["end_sec"],
        "zh": item["source_text"],
        "vi": "",
    } for item in source_data.get("segments", [])]
    if not rows:
        raise PipelineBlocked("Chưa có source_segments.json; chạy transcribe trước.")
    target = project_dir / "translation.json"
    if target.exists() and not args.overwrite:
        raise PipelineBlocked(f"Đã có {target}; dùng --overwrite nếu muốn tạo lại.")
    write_json(target, {
        "project_id": project["id"],
        "source_sha256": source_data.get("source_sha256"),
        "translator": "Codex (biên tập thủ công trong workspace; không gọi API LLM)",
        "segments": rows,
    })
    instructions = (
        f"# Yêu cầu dịch cho Codex — {project['title']}\n\n"
        "Mở translation.json trong cùng thư mục và điền trường `vi` cho từng đoạn. "
        "Dịch tự nhiên theo lời thoại phim Việt, nhất quán tên nhân vật/thuật ngữ; "
        "giữ nguyên id và timestamp; không thêm diễn biến không có trong tiếng Trung. "
        "Ưu tiên câu ngắn để khớp thời lượng. Giữ nguyên văn bản tiếng Trung để đối chiếu. "
        "Sau đó người dùng rà soát thủ công rồi chạy lệnh `subtitles`.\n"
    )
    (project_dir / "translation_instructions.md").write_text(instructions, encoding="utf-8")
    print(f"Tệp dịch đã xuất cho Codex: {target}")


def load_translation(project_dir: Path) -> tuple[dict, list[dict]]:
    data = read_json(project_dir / "translation.json")
    segments = data.get("segments")
    if not isinstance(segments, list) or not segments:
        raise PipelineBlocked("translation.json thiếu mảng segments.")
    seen = set()
    for row in segments:
        if not isinstance(row, dict):
            raise PipelineBlocked("Mỗi segment phải là JSON object.")
        key = row.get("id")
        if key in seen:
            raise PipelineBlocked(f"Segment id bị trùng: {key}")
        seen.add(key)
        if not str(row.get("vi", "")).strip():
            raise PipelineBlocked(f"Chưa có nội dung tiếng Việt cho segment {key}.")
        try:
            start, end = float(row["start_sec"]), float(row["end_sec"])
        except (KeyError, TypeError, ValueError) as exc:
            raise PipelineBlocked(f"Timestamp không hợp lệ tại segment {key}.") from exc
        if start < 0 or end <= start:
            raise PipelineBlocked(f"Khoảng thời gian không hợp lệ tại segment {key}.")
    return data, segments


def command_subtitles(args: argparse.Namespace) -> None:
    project_dir, _, rights = require_rights(args.project, args.platform, asset=True)
    translation, segments = load_translation(project_dir)
    if translation.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("translation.json không khớp SHA-256 của asset được cấp phép.")
    output = project_dir / "subtitles_vi.srt"
    write_srt(output, segments, "vi")
    long_lines = [row["id"] for row in segments if len(str(row["vi"])) > 90]
    if long_lines:
        print(f"Lưu ý: câu rất dài ở segment {long_lines}; kiểm tra tốc độ đọc và ngắt dòng.")
    print(f"Phụ đề tiếng Việt đã tạo: {output}")


def wav_duration(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as audio:
            return audio.getnframes() / float(audio.getframerate())
    except (OSError, wave.Error, ZeroDivisionError) as exc:
        raise PipelineBlocked(f"Không đọc được WAV {path}: {exc}") from exc


def command_tts(args: argparse.Namespace) -> None:
    project_dir = Path(args.project).expanduser().resolve()
    project_dir, _, rights = require_rights(args.project, args.platform, asset=True, source=Path(args.input).expanduser().resolve())
    translation, segments = load_translation(project_dir)
    if translation.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("translation.json không khớp SHA-256 của asset được cấp phép.")
    try:
        from vieneu import Vieneu
    except ImportError as exc:
        raise PipelineBlocked("Cài dependencies bằng uv pip install -r requirements-phase2.txt") from exc
    # ONNX keeps the workflow local and avoids installing a paid/hosted service.
    tts = Vieneu(backend="onnx")
    voice_dir = project_dir / "tts" / "segments"
    voice_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for index, row in enumerate(segments, start=1):
        output = voice_dir / f"{index:04}.wav"
        if output.exists() and not args.overwrite:
            raise PipelineBlocked(f"Đã có {output}; dùng --overwrite để tạo lại.")
        audio = tts.infer(str(row["vi"]), voice=args.voice)
        tts.save(audio, str(output))
        manifest.append({
            "id": row["id"],
            "start_sec": float(row["start_sec"]),
            "end_sec": float(row["end_sec"]),
            "duration_sec": round(wav_duration(output), 3),
            "voice": args.voice,
            "file": str(output.relative_to(project_dir)),
        })
        print(f"TTS {row['id']}/{len(segments)}: {output.name}")
    write_json(project_dir / "tts" / "voice_manifest.json", {
        "source_sha256": rights["asset_sha256"],
        "translation_sha256": sha256(project_dir / "translation.json"),
        "segments": manifest,
        "sample_rate": 48000,
    })
    print("TTS xong. Chưa ghép/render; kiểm tra câu dịch, giọng và độ dài từng đoạn.")


def probe_duration(ffprobe: str, media: Path) -> float:
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(media)],
        check=True, capture_output=True, text=True,
    )
    try:
        return float(json.loads(result.stdout)["format"]["duration"])
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        raise PipelineBlocked(f"Không xác định được thời lượng {media}.") from exc


def find_media_tool(name: str) -> str | None:
    located = shutil.which(name)
    if located:
        return located
    bundled = ROOT / "tools" / "ffmpeg" / f"{name}.exe"
    return str(bundled) if bundled.is_file() else None


def escape_filter_path(path: Path) -> str:
    value = path.resolve().as_posix()
    return value.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def command_render(args: argparse.Namespace) -> None:
    source = Path(args.input).expanduser().resolve()
    project_dir, project, rights = require_rights(args.project, args.platform, asset=True, source=source)
    translation, segments = load_translation(project_dir)
    tts_manifest = read_json(project_dir / "tts" / "voice_manifest.json")
    if translation.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("translation.json không khớp SHA-256 của asset được cấp phép.")
    if tts_manifest.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("TTS manifest không khớp SHA-256 của asset được cấp phép.")
    if tts_manifest.get("translation_sha256") != sha256(project_dir / "translation.json"):
        raise PipelineBlocked("translation.json đã đổi sau khi tạo TTS; tạo TTS mới.")
    manifest = tts_manifest.get("segments", [])
    if len(manifest) != len(segments):
        raise PipelineBlocked("Số tệp TTS không khớp số đoạn dịch; chạy tts lại.")
    ffmpeg, ffprobe = find_media_tool("ffmpeg"), find_media_tool("ffprobe")
    if not ffmpeg or not ffprobe:
        raise PipelineBlocked("Cần cài FFmpeg và FFprobe rồi thêm vào PATH.")
    duration = probe_duration(ffprobe, source)
    inputs: list[Path] = []
    filters: list[str] = []
    ordered = sorted(manifest, key=lambda row: float(row["start_sec"]))
    for index, row in enumerate(ordered):
        audio_path = project_dir / row["file"]
        if not audio_path.is_file():
            raise PipelineBlocked(f"Thiếu tệp giọng đọc: {audio_path}")
        start = float(row["start_sec"])
        voice_end = start + wav_duration(audio_path)
        if voice_end > duration:
            raise PipelineBlocked(f"TTS segment {row['id']} vượt quá thời lượng video; rút ngắn hoặc chỉnh timestamp.")
        if index + 1 < len(ordered):
            next_start = float(ordered[index + 1]["start_sec"])
            if voice_end > next_start + 0.15:
                raise PipelineBlocked(
                    f"TTS segment {row['id']} chồng lên lời kế tiếp. Rút gọn bản dịch hoặc chỉnh timestamp trước khi dựng."
                )
        inputs.append(audio_path)

    subtitles = project_dir / "subtitles_vi.srt"
    if not subtitles.is_file():
        raise PipelineBlocked("Chưa có subtitles_vi.srt; chạy subtitles trước.")
    drafts = project_dir / "drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    output = drafts / "preview.mp4"
    approval = drafts / "approval.json"
    if output.exists() or approval.exists():
        raise PipelineBlocked(f"Đã có bản nháp tại {drafts}; chuyển bản cũ ra nơi khác trước khi dựng lại.")

    cmd = [ffmpeg, "-hide_banner", "-nostdin", "-n", "-i", str(source)]
    for audio_path in inputs:
        cmd += ["-i", str(audio_path)]
    video_filter = (
        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"subtitles=filename='{escape_filter_path(subtitles)}':"
        "force_style='FontName=Arial,FontSize=54,Outline=3,Shadow=1,MarginV=140'"
    )
    filters.append(f"[0:v]{video_filter}[v]")
    audio_labels = []
    for index, row in enumerate(ordered):
        label = f"voice{index}"
        delay_ms = max(0, round(float(row["start_sec"]) * 1000))
        input_index = index + 1
        filters.append(f"[{input_index}:a]adelay=delays={delay_ms}:all=1[{label}]")
        audio_labels.append(f"[{label}]")
    mix_label = "joined"
    filters.append(
        "".join(audio_labels)
        + f"amix=inputs={len(audio_labels)}:duration=longest:normalize=0,"
        f"alimiter=limit=0.95,apad=whole_dur={duration:.3f}[{mix_label}]"
    )
    cmd += [
        "-filter_complex", ";".join(filters), "-map", "[v]", "-map", f"[{mix_label}]",
        "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(cmd, check=True)
    write_json(approval, {
        "status": "pending_human_approval",
        "project_id": project["id"],
        "platform": args.platform,
        "source_sha256": sha256(source),
        "video_sha256": sha256(output),
        "license_valid_until": rights["valid_until"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "audio_policy": "source audio replaced; no source music/voices carried into draft",
    })
    print(f"Bản nháp local đã tạo: {output}")
    print("Kiểm tra hình, crop, phụ đề, nhịp đọc và âm thanh trước khi approve.")


def load_approval(project_dir: Path) -> tuple[Path, dict]:
    output = project_dir / "drafts" / "preview.mp4"
    metadata = project_dir / "drafts" / "approval.json"
    if not output.is_file() or not metadata.is_file():
        raise PipelineBlocked("Không tìm thấy preview hoặc approval.json.")
    data = read_json(metadata)
    if data.get("video_sha256") != sha256(output):
        raise PipelineBlocked("Video đã đổi sau khi render; dựng và duyệt lại.")
    return output, data


def command_approve(args: argparse.Namespace) -> None:
    project_dir = Path(args.project).expanduser().resolve()
    output, data = load_approval(project_dir)
    _, _, rights = require_rights(
        args.project, data.get("platform", "YouTube"), asset=True,
    )
    if data.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("Asset hiện tại khác với source của preview này.")
    if data.get("status") != "pending_human_approval":
        raise PipelineBlocked("Preview không ở trạng thái chờ duyệt.")
    print(f"Xem đúng tệp này: {output}")
    print(f"SHA-256: {sha256(output)}")
    if input("Nhập APPROVE sau khi đã xem toàn bộ video: ").strip() != "APPROVE":
        raise PipelineBlocked("Chưa ghi nhận phê duyệt.")
    data["status"] = "approved_by_user"
    data["approved_at"] = datetime.now(timezone.utc).isoformat()
    write_json(project_dir / "drafts" / "approval.json", data)
    print("Đã ghi nhận phê duyệt local cho đúng hash.")


def command_bundle(args: argparse.Namespace) -> None:
    project_dir = Path(args.project).expanduser().resolve()
    output, approval = load_approval(project_dir)
    _, _, rights = require_rights(
        args.project, approval.get("platform", "YouTube"), asset=True,
    )
    if approval.get("source_sha256") != rights.get("asset_sha256"):
        raise PipelineBlocked("Asset hiện tại khác với source của preview này.")
    if approval.get("status") != "approved_by_user":
        raise PipelineBlocked("Cần duyệt preview trước khi tạo gói đăng thủ công.")
    if not args.caption.strip() or not args.title.strip():
        raise PipelineBlocked("Cần title và caption đã biên tập.")
    bundle = project_dir / "drafts" / "publishing_bundle.md"
    if bundle.exists():
        raise PipelineBlocked(f"Đã có {bundle}; không ghi đè.")
    bundle.write_text(
        "# Gói đăng thủ công — chưa đăng\n\n"
        f"- Video: {output.name}\n- SHA-256: {approval['video_sha256']}\n"
        f"- Nền tảng dự kiến: {approval['platform']}\n\n"
        f"## Tiêu đề\n\n{args.title.strip()}\n\n"
        f"## Caption\n\n{args.caption.strip()}\n\n"
        "## Trước khi đăng\n\n"
        "- Đăng nhập và xuất bản thủ công; pipeline không đăng bài.\n"
        "- Đánh dấu nội dung AI theo quy định đang áp dụng của nền tảng.\n"
        "- Chỉ dùng nếu giấy phép vẫn còn hiệu lực và khớp đúng asset/kênh.\n"
        "- Sau khi đăng, nhập số liệu từ analytics chính thức bằng lệnh metrics add.\n",
        encoding="utf-8",
    )
    print(f"Gói đăng thủ công đã tạo: {bundle}")


def command_metrics_add(args: argparse.Namespace) -> None:
    post_url = require_https(args.post_url, "URL bài đăng")
    recorded = _date(args.recorded_on, "recorded_on").isoformat()
    for key in ("views", "likes", "comments", "shares", "profile_visits", "link_clicks", "followers_total", "followers_gained"):
        if getattr(args, key) < 0:
            raise PipelineBlocked(f"{key} không thể âm.")
    tracker = Path(args.csv).expanduser().resolve() if args.csv else DEFAULT_METRICS
    tracker.parent.mkdir(parents=True, exist_ok=True)
    if tracker.exists():
        with tracker.open("r", newline="", encoding="utf-8-sig") as stream:
            rows = list(csv.DictReader(stream))
        if any(row.get("recorded_on") == recorded and row.get("platform", "").casefold() == args.platform.casefold() and row.get("post_url") == post_url for row in rows):
            raise PipelineBlocked("Đã có snapshot ngày này cho bài đăng đó.")
    row = {
        "recorded_on": recorded,
        "platform": args.platform,
        "post_url": post_url,
        "views": args.views,
        "likes": args.likes,
        "comments": args.comments,
        "shares": args.shares,
        "watch_minutes": args.watch_minutes,
        "avg_view_sec": args.avg_view_sec,
        "completion_rate_pct": args.completion_rate_pct,
        "profile_visits": args.profile_visits,
        "link_clicks": args.link_clicks,
        "followers_total": args.followers_total,
        "followers_gained": args.followers_gained,
        "data_source": args.data_source,
        "notes": args.notes,
    }
    exists = tracker.exists()
    with tracker.open("a", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=METRIC_FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow(row)
    print(f"Đã lưu snapshot metrics: {tracker}")


def command_metrics_report(args: argparse.Namespace) -> None:
    tracker = Path(args.csv).expanduser().resolve() if args.csv else DEFAULT_METRICS
    if not tracker.is_file():
        print("Chưa có metrics; ghi số liệu analytics sau khi bài được đăng.")
        return
    with tracker.open("r", newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row.get("platform", ""), row.get("post_url", ""))].append(row)
    if not groups:
        print("File metrics chưa có dòng dữ liệu.")
        return
    print("Platform | URL | Δ views | Engagement % | Δ followers | Avg view (s) | latest snapshot")
    for (platform, url), snapshots in sorted(groups.items()):
        snapshots.sort(key=lambda row: row.get("recorded_on", ""))
        first, last = snapshots[0], snapshots[-1]
        def number(row: dict, field: str) -> float:
            try:
                return float(row.get(field) or 0)
            except ValueError:
                return 0.0
        view_delta = number(last, "views") - number(first, "views")
        total_views = number(last, "views")
        interactions = sum(number(last, field) for field in ("likes", "comments", "shares"))
        engagement = (interactions / total_views * 100) if total_views else 0.0
        followers_delta = number(last, "followers_total") - number(first, "followers_total")
        short_url = url if len(url) < 54 else url[:51] + "..."
        print(
            f"{platform} | {short_url} | {view_delta:.0f} | {engagement:.2f}% | "
            f"{followers_delta:.0f} | {number(last, 'avg_view_sec'):.1f} | {last.get('recorded_on', '')}"
        )


def add_project_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--project", required=True, help="Đường dẫn thư mục local/projects/<slug>")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="Tạo project và rights manifest chưa xác minh")
    init.add_argument("--slug", required=True)
    init.add_argument("--title", required=True)
    init.set_defaults(func=command_init)

    verify_license = commands.add_parser("verify-license", help="Kiểm checklist giấy phép trước khi tự lấy video")
    add_project_arg(verify_license)
    verify_license.add_argument("--platform", default="YouTube")
    verify_license.set_defaults(func=command_verify_license)

    verify_asset = commands.add_parser("verify-asset", help="So SHA-256 với đúng video được cấp phép")
    add_project_arg(verify_asset)
    verify_asset.add_argument("--input", required=True)
    verify_asset.add_argument("--platform", default="YouTube")
    verify_asset.set_defaults(func=command_verify_asset)

    transcribe = commands.add_parser("transcribe", help="Nhận dạng lời thoại local bằng faster-whisper")
    add_project_arg(transcribe)
    transcribe.add_argument("--input", required=True)
    transcribe.add_argument("--platform", default="YouTube")
    transcribe.add_argument("--language", default="zh")
    transcribe.add_argument("--model", default="small")
    transcribe.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    transcribe.add_argument("--compute-type", default="int8")
    transcribe.set_defaults(func=command_transcribe)

    export = commands.add_parser("export-codex", help="Xuất JSON cho Codex dịch/biên tập thủ công")
    add_project_arg(export)
    export.add_argument("--platform", default="YouTube")
    export.add_argument("--overwrite", action="store_true")
    export.set_defaults(func=command_export_codex)

    subtitles = commands.add_parser("subtitles", help="Tạo phụ đề tiếng Việt từ translation.json")
    add_project_arg(subtitles)
    subtitles.add_argument("--platform", default="YouTube")
    subtitles.set_defaults(func=command_subtitles)

    tts = commands.add_parser("tts", help="Lồng tiếng từng câu bằng VieNeu-TTS chạy local")
    add_project_arg(tts)
    tts.add_argument("--input", required=True)
    tts.add_argument("--platform", default="YouTube")
    tts.add_argument("--voice", default="Ngọc Linh")
    tts.add_argument("--overwrite", action="store_true")
    tts.set_defaults(func=command_tts)

    render = commands.add_parser("render", help="Dựng preview dọc 9:16 bằng FFmpeg")
    add_project_arg(render)
    render.add_argument("--input", required=True)
    render.add_argument("--platform", default="YouTube")
    render.set_defaults(func=command_render)

    approve = commands.add_parser("approve", help="Duyệt thủ công đúng file/hash")
    add_project_arg(approve)
    approve.set_defaults(func=command_approve)

    bundle = commands.add_parser("publishing-bundle", help="Tạo gói đăng thủ công sau khi duyệt")
    add_project_arg(bundle)
    bundle.add_argument("--title", required=True)
    bundle.add_argument("--caption", required=True)
    bundle.set_defaults(func=command_bundle)

    metrics = commands.add_parser("metrics", help="Ghi hoặc tổng hợp số liệu lấy từ nền tảng")
    metric_commands = metrics.add_subparsers(dest="metrics_command", required=True)
    add = metric_commands.add_parser("add", help="Lưu snapshot views/engagement/followers")
    add.add_argument("--recorded-on", default=datetime.now(LOCAL_TZ).date().isoformat())
    add.add_argument("--platform", required=True)
    add.add_argument("--post-url", required=True)
    for key in ("views", "likes", "comments", "shares", "profile-visits", "link-clicks", "followers-total", "followers-gained"):
        add.add_argument("--" + key, type=int, default=0)
    add.add_argument("--watch-minutes", type=float, default=0.0)
    add.add_argument("--avg-view-sec", type=float, default=0.0)
    add.add_argument("--completion-rate-pct", type=float, default=0.0)
    add.add_argument("--data-source", default="native analytics")
    add.add_argument("--notes", default="")
    add.add_argument("--csv")
    add.set_defaults(func=command_metrics_add)
    report = metric_commands.add_parser("report", help="Tóm tắt tăng trưởng từ các snapshot")
    report.add_argument("--csv")
    report.set_defaults(func=command_metrics_report)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        args.func(args)
        return 0
    except (PipelineBlocked, subprocess.CalledProcessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
