#!/usr/bin/env python3
"""Fetch a YouTube video through Tunelio and save it for AIVISOR analysis."""
import json
import os
import sys
from pathlib import Path

import requests

API_BASE = "https://tunelio.dev"
MAX_BYTES = 1024 * 1024 * 1024

def main():
    api_key = os.environ.get("TUNELIO_API_KEY", "").strip()
    source_url = os.environ.get("SOURCE_URL", "").strip()
    output = Path(os.environ.get("OUTPUT_FILE", "work/source/reference.mp4"))
    if not api_key:
        raise SystemExit("TUNELIO_API_KEY is not configured.")
    if not source_url:
        raise SystemExit("SOURCE_URL is empty.")

    headers = {"Authorization": f"Bearer {api_key}"}
    print("Requesting a 720p download link from Tunelio...")
    response = requests.get(
        f"{API_BASE}/create",
        params={"url": source_url, "quality": "720p"},
        headers=headers,
        timeout=90,
    )
    if not response.ok:
        raise SystemExit(f"Tunelio /create failed ({response.status_code}): {response.text[:1000]}")
    payload = response.json()
    if payload.get("status") not in (None, "ok") or not payload.get("url"):
        raise SystemExit("Tunelio did not return a usable download URL: " + json.dumps(payload)[:1000])

    download_url = payload["url"]
    output.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    print(f"Downloading {payload.get('filename', 'video')} at {payload.get('quality', 'selected quality')}...")
    with requests.get(download_url, stream=True, timeout=(30, 180)) as media:
        media.raise_for_status()
        with output.open("wb") as target:
            for chunk in media.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                total += len(chunk)
                if total > MAX_BYTES:
                    raise SystemExit("Download exceeded the 1 GB workflow safety limit.")
                target.write(chunk)
    if total == 0:
        raise SystemExit("Tunelio returned an empty media file.")
    print(f"Downloaded {total:,} bytes to {output}")

if __name__ == "__main__":
    main()
