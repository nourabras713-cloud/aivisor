#!/usr/bin/env python3
"""Capture timestamped frames from a public YouTube player in headless Chromium.

No yt-dlp, cookies, API key, or full video file download is used. The browser streams
the public player and saves only sampled screenshots.
"""
import argparse
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

async def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--interval", type=float, default=1.5)
    p.add_argument("--max-duration", type=float, default=900)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True, args=[
            "--autoplay-policy=no-user-gesture-required",
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
        ])
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            device_scale_factor=1,
            user_agent=("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
        )
        page = await context.new_page()
        await page.goto(a.url, wait_until="domcontentloaded", timeout=90000)
        # Consent screens vary by region and account state; accept only the public consent prompt.
        for label in ["Accept all", "I agree", "Accept"]:
            try:
                button = page.get_by_role("button", name=label, exact=True)
                if await button.count() and await button.first.is_visible():
                    await button.first.click(timeout=2500)
                    break
            except Exception:
                pass
        try:
            await page.wait_for_function(
                "() => { const v=document.querySelector('video'); return v && v.duration>0 && v.readyState>=2; }",
                timeout=60000,
            )
        except Exception:
            title = await page.title()
            body = (await page.locator("body").inner_text())[:1200]
            raise RuntimeError(
                "YouTube player did not become playable. This can mean a bot check, "
                "consent wall, age/region restriction, or unavailable video. "
                f"Page title: {title}. Page text: {body}"
            )
        video = page.locator("video").first
        metadata = await video.evaluate("""v => ({
            duration: Number.isFinite(v.duration) ? v.duration : null,
            width: v.videoWidth, height: v.videoHeight,
            readyState: v.readyState
        })""")
        duration = min(float(metadata["duration"] or 0), a.max_duration)
        if duration <= 0:
            raise RuntimeError("YouTube player returned an invalid duration.")
        # Start playback once so the browser obtains media segments, then seek and capture.
        await video.evaluate("""async v => {
            v.muted = true;
            try { await v.play(); } catch(e) {}
        }""")
        await page.wait_for_timeout(1200)
        rows = []
        t = 0.0
        index = 1
        while t < duration:
            await video.evaluate("""async (v, t) => {
                v.pause();
                if (Math.abs(v.currentTime - t) > 0.08) {
                    await new Promise((resolve, reject) => {
                        const done = () => { cleanup(); resolve(); };
                        const fail = () => { cleanup(); reject(new Error('seek failed')); };
                        const cleanup = () => {
                            v.removeEventListener('seeked', done);
                            v.removeEventListener('error', fail);
                        };
                        v.addEventListener('seeked', done, {once:true});
                        v.addEventListener('error', fail, {once:true});
                        v.currentTime = t;
                        setTimeout(done, 12000);
                    });
                }
            }""", t)
            await page.wait_for_timeout(350)
            path = a.output / f"sample-{index:05d}.jpg"
            await video.screenshot(path=str(path), type="jpeg", quality=88, timeout=20000)
            rows.append({
                "index": index, "seconds": round(t, 3),
                "timestamp": f"{int(t//3600):02d}:{int((t%3600)//60):02d}:{t%60:06.3f}",
                "frame_path": str(path), "duration_seconds": round(min(a.interval, duration-t), 3)
            })
            index += 1
            t += max(0.5, a.interval)
        result = {
            "source_url": a.url, "title": await page.title(),
            "duration_seconds": metadata["duration"],
            "captured_duration_seconds": duration,
            "player_dimensions": {"width": metadata["width"], "height": metadata["height"]},
            "sample_interval_seconds": a.interval,
            "audio_capture": "not captured by browser-frame mode",
            "samples": rows,
        }
        (a.output / "browser-capture.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        await browser.close()
        print(json.dumps({"status":"completed","frames":len(rows),"duration_seconds":duration}))

if __name__ == "__main__":
    asyncio.run(main())
