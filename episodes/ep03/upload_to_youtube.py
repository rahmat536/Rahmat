#!/usr/bin/env python3
"""Reusable YouTube Data API v3 uploader for The Wealth Desk.

Defaults to privacyStatus="private" (or scheduled publishAt) so nothing goes
public accidentally without your final review in YouTube Studio.

Prerequisites (install once locally or in VM):
    pip install google-api-python-client google-auth-oauthlib google-auth-httplib2

Auth (NEVER commit secrets to GitHub):
    Place OAuth client JSON at ./client_secrets.json (or set YOUTUBE_CLIENT_SECRETS).
    First run opens OAuth consent once and caches token.json locally.
    On headless VMs, pre-generate token.json on desktop or pass YOUTUBE_TOKEN_JSON.

Usage:
    python3 upload_to_youtube.py \\
      --video out/wealth_desk_ep03_master.mp4 \\
      --thumbnail out/thumbnail_ep03_ab.jpg \\
      --captions out/captions_ep03.srt \\
      --title "The $48,000 Car Payment Mistake (The Real $1.12M Cost)" \\
      --privacy private \\
      --publish-at 2027-01-10T14:30:00Z
"""

import argparse
import os
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def get_service():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token_path = Path(os.environ.get("YOUTUBE_TOKEN_JSON", "token.json"))
    secrets_path = Path(os.environ.get("YOUTUBE_CLIENT_SECRETS", "client_secrets.json"))

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secrets_path.exists():
                raise SystemExit(
                    f"Missing OAuth client secrets file: {secrets_path}. "
                    "Download from Google Cloud Console (YouTube Data API v3)."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def main():
    parser = argparse.ArgumentParser(description="Upload The Wealth Desk episode to YouTube")
    parser.add_argument("--video", required=True, help="Path to MP4 file")
    parser.add_argument("--thumbnail", help="Path to JPG/PNG thumbnail (<2 MB)")
    parser.add_argument("--captions", help="Path to SRT captions file")
    parser.add_argument("--title", required=True, help="Video title (<=100 chars)")
    parser.add_argument("--description-file", help="Path to markdown/text description")
    parser.add_argument("--tags", default="personal finance,investing,compound interest,the wealth desk")
    parser.add_argument("--category-id", default="27", help="27 = Education")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    parser.add_argument("--publish-at", help="Optional RFC3339 schedule time (requires --privacy private)")
    parser.add_argument("--dry-run", action="store_true", help="Print payload without uploading")
    args = parser.parse_args()

    description = ""
    if args.description_file:
        description = Path(args.description_file).read_text()

    body = {
        "snippet": {
            "title": args.title[:100],
            "description": description[:5000],
            "tags": [t.strip() for t in args.tags.split(",") if t.strip()],
            "categoryId": args.category_id,
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": "private" if args.publish_at else args.privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    if args.publish_at:
        body["status"]["publishAt"] = args.publish_at

    if args.dry_run:
        import json
        print("DRY RUN — payload verified:")
        print(json.dumps(body, indent=2))
        print(f"Video exists: {Path(args.video).exists()} | Thumbnail: {args.thumbnail} | Captions: {args.captions}")
        return

    from googleapiclient.http import MediaFileUpload

    yt = get_service()
    media = MediaFileUpload(args.video, chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)

    print("Uploading video...")
    response = None
    while response is None:
        status, response = req.next_chunk()
        if status:
            print(f"  {int(status.progress() * 100)}% uploaded")

    video_id = response["id"]
    print(f"Uploaded! Video ID: {video_id} -> https://studio.youtube.com/video/{video_id}/edit")

    if args.thumbnail and Path(args.thumbnail).exists():
        print("Uploading thumbnail...")
        yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(args.thumbnail)).execute()
        print("Thumbnail set.")

    if args.captions and Path(args.captions).exists():
        print("Uploading captions (.srt)...")
        yt.captions().insert(
            part="snippet",
            body={"snippet": {"videoId": video_id, "language": "en", "name": "English (Verified)", "isDraft": False}},
            media_body=MediaFileUpload(args.captions, mimetype="application/octet-stream"),
        ).execute()
        print("Captions uploaded.")


if __name__ == "__main__":
    main()
