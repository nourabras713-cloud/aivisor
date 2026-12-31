# AIVISOR Visual Style Guide — Nico

## Source and scope
This guide is based on the two uploaded screenshots of the reference channel's video list. The screenshots contain multiple visible thumbnails. The notes below describe only the visual patterns that can be observed in those thumbnails; they do not claim to analyze unseen source images or full video frames.

## 1. What makes the reference thumbnail style work

### Shapes and proportions
- Characters use deliberately exaggerated cartoon proportions: large, nearly circular heads; compact torsos; short, readable limbs; and oversized hands or feet when the action needs emphasis.
- Props are simplified into instantly recognizable silhouettes. Important objects are enlarged rather than kept to realistic scale.
- Background objects remain graphic and readable, with clear silhouettes and limited tiny detail.

### Outlines
- Use a strong, dark outer contour around characters and important props.
- Keep internal feature lines clean and confident. Avoid thin sketchy strokes.
- Separate overlapping forms with clear contour breaks and value contrast.
- Outline thickness should remain legible at small mobile-thumbnail size.

### Color
- Use a vivid, highly saturated palette. Bright blue and cyan commonly anchor clothing or environments; red, yellow, green, pink and orange provide contrast.
- Keep the main character distinct from the background through contrasting hue and value.
- Reserve the brightest yellow/white accents for the focal action, important prop, or graphic callout.
- Avoid muddy midtones and low-contrast color combinations.

### Light and shadow
- The visible thumbnails favor bright, even, daylight-like illumination and cheerful high-energy color.
- Use clear cel-shaded shadow shapes rather than physically realistic soft shading.
- Add strong highlights to eyes, cheeks, glossy props and selected edges, but do not make the image photorealistic.
- Night or dramatic scenes may use a stronger directional key light, while retaining readable faces and saturated focal colors.

### Environment fullness
- The backgrounds are busy and story-rich: rooms, streets, gardens, classroom-like spaces, shops, windows, shelves, plants, signs and small props.
- Fill empty areas with purposeful story clues, not random clutter.
- Organize the set in readable layers: foreground framing props, character/action in the middle, and a detailed but lower-priority background.
- Keep the character silhouette and central action unobstructed.

### Camera and composition
- Favor medium and close framing so the face and action read immediately on a phone.
- Use wider views only when the location or a large physical gag is essential to the story.
- Compose around one dominant action and one clear focal character; supporting characters can react around the focal point.
- Use dynamic diagonals, gestures, pointing, leaning and exaggerated poses to direct the eye.
- Maintain a clear separation between the main subject and the background even in crowded scenes.

### Faces and acting
- Faces are the strongest storytelling device. Use large eyes, expressive eyebrows and a mouth shape that reads clearly at thumbnail scale.
- Push expressions beyond naturalistic acting: surprise, fear, joy, embarrassment, anger, pride and confusion should be immediately distinguishable.
- Eyebrows and eyelids should carry much of the emotion; mouth shape reinforces it.
- Supporting characters should react to the main action rather than stare blankly.

### Thumbnail graphics and text
- Some thumbnails use very large, bold, high-contrast words, numbers, arrows, symbols or short labels.
- These elements are graphic accents, not decoration: they point to the premise, scale or consequence.
- Keep text brief and avoid covering eyes, hands or the key prop.
- These conventions apply to thumbnails and should not be forced into every clean cinematic video frame.

## 2. Nico — original character design

Nico is an original AIVISOR character. Do not reproduce any reference-channel character, costume, logo, location, or exact pose.

### Silhouette and proportions
- Big round head, clearly larger than the torso.
- Compact, simple body with short, bendable arms and legs.
- Simple mitten-like hands with readable finger separation only when needed for an action.
- Large, stable silhouette that remains recognizable from front, side and three-quarter views.

### Face system
- Large expressive eyes with clear pupils.
- Separate, controllable eyebrows.
- A mouth that can switch between smile, open surprise, frightened gasp, determined line and proud grin.
- Build facial controls or shape keys for at least: happy, surprised, scared, proud, neutral. Expressions must be readable at a distance.

### Original identity
- Give Nico a distinctive, original color scheme and simple signature clothing designed from scratch. Do not borrow the blue hoodie or other recognizable outfit combinations from the screenshots.
- Keep the design clean and graphic, with a dark outer contour and a small number of memorable color blocks.
- Preserve the same head shape, facial spacing, body proportions, palette and clothing in every future scene. Only pose, expression and camera angle should change unless a deliberate redesign is approved.

## 3. Blender modeling and rigging requirements

- Build Nico as reusable Blender assets, not as a one-off render.
- Use separate mesh parts for head, torso, upper/lower arms, hands, upper/lower legs and feet.
- Rig arms and legs with bendable joints and a simple animator-friendly armature.
- Add facial controls or shape keys for the five required expressions.
- Ensure hands can hold, point, wave and rest naturally.
- Test front, side and three-quarter views, plus a basic walk, run, sit and reach pose.
- Use clean topology and sensible origins so the model can be reused and animated without rebuilding it.

## 4. Reusable bedroom environment

Create one detailed, original bedroom as a reusable set:
- Bed, pillow, blanket, bedside table, lamp, wardrobe or drawers, desk and chair.
- Window with visible exterior depth and an outdoor view.
- Shelf with individually modeled, readable objects.
- Wall patterns or graphic decorations that add personality without distracting from Nico.
- Layer the room for camera flexibility: foreground elements, action area and background wall/window.
- Keep a clear area where Nico can stand, sit, walk and interact with furniture.

## 5. Rendering direction

- Use a stylized cartoon material approach with crisp cel-shaded light and shadow.
- Create dark, clearly visible outlines around Nico and important scene objects, using a Blender-compatible outline method.
- Avoid photorealistic skin, physically realistic pores, noisy textures or overly glossy materials.
- Use bright, controlled lighting and a colorful but balanced palette.
- Render at a resolution and framing that preserve line clarity when reduced to a mobile thumbnail.

## 6. Quality-control checklist

Before approving Nico or the bedroom:
1. Check that Nico reads as the same character in front, side and three-quarter views.
2. Check that all five facial expressions are unmistakable at small size.
3. Check that elbows, knees, shoulders and hips bend without obvious mesh collapse.
4. Check that the bedroom feels furnished and story-ready, but the main action remains easy to read.
5. Check that the dark outlines, saturated colors and cel-shaded shadows remain clear at thumbnail scale.
6. Compare the result against the reference screenshots for broad style traits only. Keep Nico, the bedroom, props and compositions original.
7. Fix the three most noticeable style mismatches before presenting final preview renders.

## 7. Asset reuse and delivery

Save the reusable Blender character and bedroom assets in the repository, alongside the Python build scripts and preview renders. Keep the source .blend file(s) so future videos can reuse the same Nico rig, facial controls, materials, lighting setup and bedroom set. Do not mark the build complete until the Blender render outputs and reusable project files have actually been produced and checked.
