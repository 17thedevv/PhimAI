#!/usr/bin/env python3
"""Fail-closed local preparation for an authorized short-drama promo.

This script never downloads media or publishes to social networks. A rights
manifest tied to one campaign and one asset is required before FFmpeg runs.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRACKER = Path.home() / ".codex" / "phase1_revenue.csv"
USER_LOCAL_TZ = timezone(timedelta(hours=7))


class PipelineBlocked(Exception):
    pass


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PipelineBlocked(f"Cannot read JSON file {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PipelineBlocked(f"Expected a JSON object in {path}")
    return value


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_https(value: str, label: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise PipelineBlocked(f"{label} must be an HTTPS URL")
    return value


def rights_issues(
    campaign: dict,
    rights: dict,
    rights_path: Path,
    platform: str,
    needs_subtitles: bool = False,
    needs_voiceover: bool = False,
) -> list[str]:
    issues: list[str] = []
    campaign_id = campaign.get("id")
    if rights.get("campaign_id") != campaign_id:
        issues.append("Rights manifest campaign_id does not match the campaign.")
    if rights.get("verified") is not True:
        issues.append("Rights manifest is not marked verified by the user.")
    if not rights.get("grantor"):
        issues.append("Grantor or rights holder is missing.")

    evidence = rights.get("license_evidence")
    if not evidence:
        issues.append("Written license evidence URL or file is missing.")
    elif isinstance(evidence, str) and evidence.startswith("https://"):
        pass
    elif isinstance(evidence, str):
        evidence_path = Path(evidence)
        if not evidence_path.is_absolute():
            evidence_path = rights_path.parent / evidence_path
        if not evidence_path.is_file():
            issues.append("The referenced written license evidence file does not exist.")
    else:
        issues.append("License evidence must be an HTTPS URL or a local file path.")

    territories = {str(item).casefold() for item in rights.get("territories", [])}
    if not territories.intersection({"vn", "vietnam", "global", "worldwide"}):
        issues.append("Vietnam or global territory is not explicitly granted.")
    languages = {str(item).casefold() for item in rights.get("languages", [])}
    if not languages.intersection({"vi", "vietnamese", "tiếng việt"}):
        issues.append("Vietnamese language rights are not explicitly granted.")
    platforms = {str(item).casefold() for item in rights.get("platforms", [])}
    if platform.casefold() not in platforms:
        issues.append(f"{platform} is not listed in the granted platforms.")

    expiry = rights.get("valid_until")
    try:
        if not expiry or date.fromisoformat(str(expiry)) < datetime.now(USER_LOCAL_TZ).date():
            issues.append("A current license expiry date is missing or expired.")
    except ValueError:
        issues.append("valid_until must use YYYY-MM-DD.")

    try:
        reviewed_on = date.fromisoformat(str(campaign.get("checked_date") or ""))
        if reviewed_on != datetime.now(USER_LOCAL_TZ).date():
            issues.append("Campaign status check is stale; verify the offer again and update checked_date.")
    except ValueError:
        issues.append("Campaign checked_date is missing or invalid.")

    for key, label in (
        ("commercial_use", "Commercial use"),
        ("allow_edit", "Video editing"),
    ):
        if rights.get(key) is not True:
            issues.append(f"{label} permission is not explicitly granted.")
    if needs_subtitles:
        if rights.get("allow_translate") is not True:
            issues.append("Translation permission is not explicitly granted.")
        if rights.get("allow_subtitles") is not True:
            issues.append("Subtitle permission is not explicitly granted.")
    if needs_voiceover and rights.get("allow_voiceover") is not True:
        issues.append("Voiceover permission is not explicitly granted.")
    if not needs_voiceover and rights.get("allow_original_audio") is not True:
        issues.append("Original audio permission is missing and no voiceover was supplied.")
    if not rights.get("asset_sha256"):
        issues.append("The rights manifest is not tied to an authorized asset SHA-256.")
    if campaign.get("status_at_review") != "open":
        issues.append("Campaign was not recorded as open; re-check its current status.")
    return issues


def load_campaign_and_rights(args: argparse.Namespace) -> tuple[dict, dict, Path]:
    campaign_path = Path(args.campaign).resolve()
    rights_path = Path(args.rights).resolve()
    return read_json(campaign_path), read_json(rights_path), rights_path


def command_show(args: argparse.Namespace) -> None:
    campaign = read_json(Path(args.campaign).resolve())
    print(json.dumps(campaign, ensure_ascii=False, indent=2))


def command_verify(args: argparse.Namespace) -> None:
    campaign, rights, rights_path = load_campaign_and_rights(args)
    issues = rights_issues(campaign, rights, rights_path, args.platform)
    if issues:
        print("BLOCKED — rights verification did not pass:")
        for issue in issues:
            print(f"- {issue}")
        raise PipelineBlocked("No media was read or processed.")
    print("Rights manifest passed the required checks.")


def escape_filter_path(path: Path) -> str:
    value = path.resolve().as_posix()
    return value.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def command_prepare(args: argparse.Namespace) -> None:
    campaign, rights, rights_path = load_campaign_and_rights(args)
    source = Path(args.input_video).resolve()
    subtitle = Path(args.subtitles).resolve() if args.subtitles else None
    voiceover = Path(args.voiceover).resolve() if args.voiceover else None
    output_dir = Path(args.output_dir).resolve()
    platform = args.platform

    issues = rights_issues(
        campaign,
        rights,
        rights_path,
        platform,
        needs_subtitles=subtitle is not None,
        needs_voiceover=voiceover is not None,
    )
    if not source.is_file():
        issues.append("Authorized input video file does not exist.")
    if subtitle and not subtitle.is_file():
        issues.append("Vietnamese subtitle file does not exist.")
    if voiceover and not voiceover.is_file():
        issues.append("Voiceover file does not exist.")
    if source.is_file() and rights.get("asset_sha256") != sha256(source):
        issues.append("Input video SHA-256 does not match the authorized asset in the rights manifest.")
    if not args.caption.strip():
        issues.append("A reviewed draft caption is required.")
    try:
        tracking_url = require_https(args.tracking_url, "Tracking link")
    except PipelineBlocked as exc:
        issues.append(str(exc))

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        issues.append("FFmpeg is not installed or is not on PATH.")
    if issues:
        print("BLOCKED — no video was processed:")
        for issue in issues:
            print(f"- {issue}")
        raise PipelineBlocked("Rights, asset, or input checks failed.")

    output_dir.mkdir(parents=True, exist_ok=True)
    preview = output_dir / "preview.mp4"
    approval_path = output_dir / "approval.json"
    if preview.exists() or approval_path.exists():
        raise PipelineBlocked(f"Refusing to overwrite an existing draft in {output_dir}")

    filters = [
        "scale=1080:1920:force_original_aspect_ratio=increase",
        "crop=1080:1920",
    ]
    if subtitle:
        filters.append(f"subtitles=filename='{escape_filter_path(subtitle)}'")
    cmd = [ffmpeg, "-hide_banner", "-nostdin", "-n", "-i", str(source)]
    if voiceover:
        cmd += ["-i", str(voiceover)]
    cmd += ["-vf", ",".join(filters), "-map", "0:v:0"]
    if voiceover:
        cmd += ["-map", "1:a:0", "-shortest", "-c:a", "aac", "-b:a", "128k"]
    elif rights.get("allow_original_audio") is True:
        cmd += ["-map", "0:a?", "-c:a", "aac", "-b:a", "128k"]
    else:
        cmd += ["-an"]
    cmd += [
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(preview),
    ]
    subprocess.run(cmd, check=True)

    metadata = {
        "status": "pending_human_approval",
        "campaign_id": campaign["id"],
        "platform": platform,
        "input_sha256": sha256(source),
        "preview_sha256": sha256(preview),
        "caption": args.caption.strip(),
        "tracking_url": tracking_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    write_json(approval_path, metadata)
    print(f"Draft created at {preview}")
    print(f"Review it, then run approve --draft-dir {output_dir}")


def load_draft(output_dir: Path) -> tuple[Path, Path, dict]:
    preview = output_dir / "preview.mp4"
    approval_path = output_dir / "approval.json"
    if not preview.is_file() or not approval_path.is_file():
        raise PipelineBlocked("Draft preview or approval record is missing.")
    approval = read_json(approval_path)
    if approval.get("preview_sha256") != sha256(preview):
        raise PipelineBlocked("Preview changed after preparation; create and review a fresh draft.")
    return preview, approval_path, approval


def command_approve(args: argparse.Namespace) -> None:
    output_dir = Path(args.draft_dir).resolve()
    preview, approval_path, approval = load_draft(output_dir)
    if approval.get("status") != "pending_human_approval":
        raise PipelineBlocked("This draft is not awaiting approval.")
    print(f"Preview SHA-256: {sha256(preview)}")
    print(f"Review file: {preview}")
    answer = input("Type APPROVE only after you have reviewed this exact draft: ").strip()
    if answer != "APPROVE":
        raise PipelineBlocked("Approval not recorded.")
    approval["status"] = "approved_by_user"
    approval["approved_at"] = datetime.now(timezone.utc).isoformat()
    write_json(approval_path, approval)
    print("Approval recorded for this exact preview hash.")


def command_handoff(args: argparse.Namespace) -> None:
    output_dir = Path(args.draft_dir).resolve()
    preview, _, approval = load_draft(output_dir)
    if approval.get("status") != "approved_by_user":
        raise PipelineBlocked("Human approval is required before creating the publish handoff.")
    tracking_url = require_https(args.tracking_url, "Tracking link")
    if tracking_url != approval.get("tracking_url"):
        raise PipelineBlocked("Tracking link differs from the one shown in the approved draft.")
    bundle = output_dir / "publish_handoff.md"
    if bundle.exists():
        raise PipelineBlocked(f"Refusing to overwrite {bundle}")
    content = (
        "# Publish handoff — manual action required\n\n"
        f"- Campaign: {approval['campaign_id']}\n"
        f"- Platform: {approval['platform']}\n"
        f"- Approved video: {preview.name}\n"
        f"- Video SHA-256: {approval['preview_sha256']}\n"
        f"- Tracking link: {tracking_url}\n\n"
        "## Caption\n\n"
        f"{approval['caption']}\n\n"
        "## Before publishing\n\n"
        "- Verify the offer still accepts this country and platform.\n"
        "- Add the platform's required branded-content disclosure.\n"
        "- Publish manually from the approved account; this script does not post.\n"
        "- Save the public post URL for revenue tracking.\n"
    )
    bundle.write_text(content, encoding="utf-8")
    print(f"Manual handoff created: {bundle}")


def command_track(args: argparse.Namespace) -> None:
    tracker = Path(args.csv).expanduser().resolve() if args.csv else DEFAULT_TRACKER
    post_url = require_https(args.post_url, "Public post URL")
    tracking_url = require_https(args.tracking_url, "Tracking link")
    tracker.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "recorded_at", "campaign_id", "platform", "post_url", "tracking_url",
        "clicks", "valid_conversions", "pending_commission",
        "approved_commission", "currency", "payout_status",
    ]
    exists = tracker.exists()
    with tracker.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "campaign_id": args.campaign_id,
            "platform": args.platform,
            "post_url": post_url,
            "tracking_url": tracking_url,
            "clicks": args.clicks,
            "valid_conversions": args.valid_conversions,
            "pending_commission": args.pending_commission,
            "approved_commission": args.approved_commission,
            "currency": args.currency,
            "payout_status": args.payout_status,
        })
    print(f"Metrics recorded from the platform's report: {tracker}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    show = commands.add_parser("show", help="Show the campaign record")
    show.add_argument("--campaign", required=True)
    show.set_defaults(func=command_show)

    verify = commands.add_parser("verify", help="Fail-closed rights verification")
    verify.add_argument("--campaign", required=True)
    verify.add_argument("--rights", required=True)
    verify.add_argument("--platform", required=True)
    verify.set_defaults(func=command_verify)

    prepare = commands.add_parser("prepare", help="Create a local FFmpeg draft after rights checks")
    prepare.add_argument("--campaign", required=True)
    prepare.add_argument("--rights", required=True)
    prepare.add_argument("--platform", required=True)
    prepare.add_argument("--input-video", required=True)
    prepare.add_argument("--subtitles")
    prepare.add_argument("--voiceover")
    prepare.add_argument("--caption", required=True)
    prepare.add_argument("--tracking-url", required=True)
    prepare.add_argument("--output-dir", required=True)
    prepare.set_defaults(func=command_prepare)

    approve = commands.add_parser("approve", help="Record interactive approval for a reviewed preview")
    approve.add_argument("--draft-dir", required=True)
    approve.set_defaults(func=command_approve)

    handoff = commands.add_parser("handoff", help="Create a manual publish bundle after approval")
    handoff.add_argument("--draft-dir", required=True)
    handoff.add_argument("--tracking-url", required=True)
    handoff.set_defaults(func=command_handoff)

    track = commands.add_parser("track", help="Record metrics copied from the platform report")
    track.add_argument("--campaign-id", required=True)
    track.add_argument("--platform", required=True)
    track.add_argument("--post-url", required=True)
    track.add_argument("--tracking-url", required=True)
    track.add_argument("--clicks", type=int, required=True)
    track.add_argument("--valid-conversions", type=int, required=True)
    track.add_argument("--pending-commission", type=float, required=True)
    track.add_argument("--approved-commission", type=float, required=True)
    track.add_argument("--currency", required=True)
    track.add_argument("--payout-status", required=True)
    track.add_argument("--csv")
    track.set_defaults(func=command_track)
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
