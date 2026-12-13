# Phase 1 pipeline (local, fail-closed)

Pipeline status: the Dreagen DramaBox task is identified, but its exact GEO and media license have not been verified. The supplied rights template is intentionally incomplete. The pipeline must stop at Rights Verification until the user has official written terms for the exact asset, country, language and channel.

The script uses Python's standard library and local FFmpeg. It does not call a paid API, download assets, create affiliate links, publish posts or modify a platform account. The user must acquire any asset through the official campaign after verifying permission, supply translated subtitles/voiceover, review the draft, and publish manually.

1. Campaign Discovery: read the public campaign record in data/campaigns/.
2. Rights Verification: provide a completed rights manifest with explicit VN, Vietnamese, channel, commercial, editing and asset-hash permission.
3. Authorized Video Acquisition: manually obtain the permitted asset from the official platform and match its SHA-256 in the manifest.
4. Vietnamese Localization: provide the user-approved SRT and, if allowed, voiceover file. Translation is not sent to an API.
5. Video Processing: run the local FFmpeg transformation. The output is a draft only.
6. Human Approval: inspect the video and type APPROVE in the local command to record approval for the exact file hash.
7. Publishing: the handoff command prepares a posting bundle. The user publishes manually in the approved account.
8. Revenue Tracking: record clicks, confirmed conversions and approved commission from the platform's own report.

Example commands:

    python scripts/phase1_pipeline.py show --campaign data/campaigns/dreagen_dbx2plz.json
    python scripts/phase1_pipeline.py verify --campaign data/campaigns/dreagen_dbx2plz.json --rights data/rights/dbx2plz.rights.template.json --platform TikTok

The verify command is expected to block with the current template. No task has been claimed, and no video is currently authorized for processing.
