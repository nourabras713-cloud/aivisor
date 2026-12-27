# Remotion Cloud Workspace

A standalone Remotion project kept inside the AIVISOR repository under `remotion-cloud/`.
It does not change the existing AIVISOR app.

## Run in GitHub Codespaces

1. Open this repository in GitHub and create/open a Codespace on branch `remotion-cloud-setup`.
2. In the terminal:

```bash
cd remotion-cloud
npm install
npm run dev
```

3. Open forwarded port 3000 to use Remotion Studio.

## Render the sample video

```bash
npm run render:video
```

Output: `out/intro-video.mp4`

## Render the three Facebook images

```bash
npm run render:images
```

Outputs: `out/post-1.png`, `out/post-2.png`, and `out/post-3.png`.

The images are 1080x1350 (4:5). The sample video is 1080x1920 (9:16), 10 seconds, 30 fps.

## Google Drive

The project is cloud-hosted in Codespaces. After rendering, download files from `out/` and upload them to Google Drive. Automatic Drive sync has not been configured yet.
