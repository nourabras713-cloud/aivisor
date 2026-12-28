# KITO-Histoire reference analysis — partial capture

> Status: PARTIAL. The supplied screen recording is 81.48 seconds. The YouTube player visible near the end shows source position 1:18 / 18:21. This file therefore covers only approximately the first 78 seconds (about 7.1%) of the source video, not the full 18:21.

## Verified media facts
- Screen-recording duration: 81.479 s
- Video stream: H.264, 1106×512, 30 fps
- Audio stream: AAC, stereo, 44.1 kHz
- Audio loudness scan: mean -18.6 dBFS, peak -0.5 dBFS
- The final ~3 seconds include YouTube/player or phone UI and must not be treated as source footage.
- 41 visual samples were extracted at roughly 2-second intervals for this first pass.

## Observable visual language
- Stylized 3D/cartoon animation with a consistent, bright, warm, saturated world.
- Large expressive heads/faces, simplified bodies, clear silhouettes, exaggerated brows/eyes/mouths.
- Recurring locations and props: green vehicle, garage/workshop, outdoor street/courtyard, crowd of children/characters.
- Shot coverage alternates wide establishing views, medium character/action views, close reaction shots, and low-angle/detail shots.
- Character reactions and group reactions are a major visual storytelling device.
- Spatial continuity matters: the same vehicle and courtyard/garage appear across multiple angles.

## Time-coded visual beats (approximate; based on sampled frames)
| Time | Observable content | Likely editorial function |
|---|---|---|
| 00:00–00:04 | Wide garage/workshop with characters and vehicle; cut to clock/sign detail. | Establish location and a time/context cue. |
| 00:04–00:10 | Exterior courtyard/street with green vehicle; low detail view of wheel/underside. | Expand geography, then isolate a story-relevant prop. |
| 00:10–00:18 | Red-clothed character beside vehicle; medium/close reactions. | Establish a central character and relationship to the vehicle. |
| 00:18–00:26 | Group of children/characters; driver/occupant inside vehicle; another character crosses the space. | Introduce witnesses and alternate points of view. |
| 00:26–00:36 | Close and medium views of a bespectacled character, vehicle, and red-clothed character. | Reaction coverage and spatial continuity. |
| 00:36–00:46 | Red-clothed character isolated; taller, larger character with dark/yellow clothing and surrounding group. | Introduce a contrasting character and raise social tension. |
| 00:46–01:00 | Face-to-face confrontation; close reactions, medium group coverage, and a character down on the ground near the end. | Visual conflict/escalation. |
| 01:00–01:10 | Close reactions; character holding/looking at a phone; sad/surprised expressions. | Shift attention to emotional consequences and witnesses. |
| 01:10–01:18 | Elevated wide group view, over-shoulder angle, then return to garage/workshop. | Re-establish group geography and transition to the next beat. |
| 01:18–01:21.5 | YouTube controls/phone UI visible. | Recording UI, not original animation. Exclude. |

## Reusable production rules for original work
1. Build a character bible: front/side/three-quarter views, fixed proportions, colors, clothing, and expression sheet.
2. Build a location bible: garage, courtyard, street, vehicle, props, and consistent lighting.
3. Use a coverage pattern: wide for geography → medium for action → close-up for emotion → detail insert for clue/prop.
4. Give every shot a story function; avoid angle changes that do not reveal information or reaction.
5. Keep action readable on a phone screen: clear silhouettes, strong facial expressions, uncluttered foreground.
6. Animate within shots: head turns, eye direction, hands, body weight shifts, vehicle movement, and background life.
7. Preserve continuity of screen direction, prop placement, character positions, and eyelines.
8. Use original characters, dialogue, story, and assets. Reuse the visual grammar, not the exact character designs, plot, or shot-for-shot sequence.

## Potential strengths visible in this segment
- Instantly legible cartoon world and expressive faces.
- Recurring prop/location gives the sequence visual cohesion.
- Group reactions can amplify emotion and make a conflict easier to understand.
- Shot-size variation prevents the visual field from feeling static.
- A vehicle and a confrontation provide concrete visual questions that can keep viewers curious.

These are plausible attention mechanisms, not proven causes of high views. No retention graph, CTR, audience analytics, or confirmed view count for this exact upload was available in the supplied file.

## Gaps / not yet verifiable
- The uploaded capture is not the full source video.
- The story and exact plot cannot be reliably reconstructed from this short visual segment alone.
- The soundtrack is present, but no trusted transcript or voice analysis was generated in this pass. Narrator language, accent, pacing, pauses, emotional delivery, and word-to-shot synchronization remain unverified.
- Music and sound effects have not been separated or classified.
- Camera movement cannot be fully inferred from still samples; dense frame-to-frame optical flow is required.
- Exact shot boundaries require a cut detector plus manual review; the timeline above is a visual-beat map, not a frame-accurate edit decision list.

## Required AIVISOR pipeline
1. Input: full original MP4 (not a screen recording if possible).
2. Probe: ffprobe metadata and stream layout.
3. Visual: PySceneDetect + OpenCV frame sampling, shot boundaries, motion vectors, color/light metrics, contact sheets.
4. Vision: optional vision-language pass on selected frames for shot size, angle, composition, action, and continuity.
5. Audio: FFmpeg extraction; Faster-Whisper transcript with timestamps; optional librosa/Essentia soundscape features and manual verification.
6. Story: align transcript beats to visual shots; map hook, setup, conflict, escalation, payoff, and CTA.
7. Production JSON: scene ID, duration, narration segment, character/location refs, shot size, angle, camera move, action, sound cues, transition, and asset requirements.
8. Remotion: render from original assets and the production JSON. Remotion assembles and animates assets; it does not itself generate consistent 3D characters or environments.

## Current project state
- Existing Remotion workspace: `remotion-cloud/`.
- Existing deterministic video analyzer: `remotion-cloud/video-intelligence/analyze_video.py` (FFmpeg/ffprobe, PySceneDetect, OpenCV, contact sheet, audio extraction).
- Existing browser-based YouTube capture failed because GitHub Actions' cloud IP was blocked by YouTube. Do not rerun the same browser capture expecting a different result.
- The new local-file route should use the uploaded MP4 as `--input`; audio transcription is an optional add-on and must be installed separately.
- No new finished Remotion video has been rendered from this reference yet.

## Next required input
Upload the remaining source video from 01:18 to 18:21, or preferably the original complete MP4. Then repeat the analysis over the full timeline and generate the complete scene-by-scene production JSON.
