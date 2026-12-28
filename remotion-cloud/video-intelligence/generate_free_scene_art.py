#!/usr/bin/env python3
"""Create original, royalty-free vector scene artwork from an AIVISOR scene plan.

This is a deterministic offline fallback, not an AI image generator. It guarantees
that every timed scene has a distinct editable SVG visual without paid services.
"""
import argparse, html, json, math, re
from pathlib import Path

PALETTES = [
    ("#071827", "#17445a", "#d6a45e", "#0c2531"),
    ("#17152b", "#43345e", "#e4a96b", "#171c34"),
    ("#10221f", "#315b4a", "#e6c77b", "#0b1718"),
    ("#241b19", "#694333", "#e5ad70", "#171313"),
    ("#101d31", "#31527a", "#a8c7df", "#091321"),
]
TERMS = {
    "night": ["night", "dark", "midnight", "ليل", "ليلاً", "ظلام"],
    "water": ["sea", "ocean", "river", "water", "ship", "بحر", "ماء", "نهر", "سفينة"],
    "city": ["city", "street", "town", "building", "مدينة", "شارع", "مبنى"],
    "forest": ["forest", "jungle", "tree", "woods", "غابة", "شجرة", "أشجار"],
    "desert": ["desert", "sand", "sun", "الصحراء", "رمال", "شمس"],
}
def kind(text):
    t=text.lower()
    for k, words in TERMS.items():
        if any(w in t for w in words): return k
    return "city"
def svg_for(scene, i):
    bg, mid, gold, deep = PALETTES[i % len(PALETTES)]
    k=kind(scene.get("text",""))
    title=html.escape((scene.get("title") or "A story unfolds")[:88])
    # Layered silhouettes and atmospheric geometry are deliberately original.
    if k=="water":
        environment=f'<path d="M0 590 Q180 540 360 590 T720 580 T1080 590 T1440 570 T1920 590 V1080 H0Z" fill="{mid}"/><path d="M0 700 Q260 650 520 710 T1040 690 T1560 710 T1920 680" fill="none" stroke="{gold}" stroke-width="5" opacity=".55"/><path d="M0 820 Q250 770 500 830 T1000 810 T1500 830 T1920 800 V1080H0Z" fill="{deep}"/><path d="M1320 570 l210 -110 180 110z" fill="{gold}" opacity=".7"/>'
    elif k=="forest":
        trees=[]
        for x in range(-40,2050,190):
            h=260+(x//190%3)*65
            trees.append(f'<path d="M{x} 820 L{x+80} {820-h} L{x+160} 820Z" fill="{deep if x%2 else mid}" opacity=".9"/><rect x="{x+72}" y="810" width="16" height="220" fill="#171a18"/>')
        environment="".join(trees)+f'<path d="M0 880 Q500 760 960 890 T1920 850 V1080H0Z" fill="{deep}"/>'
    elif k=="desert":
        environment=f'<circle cx="1450" cy="280" r="115" fill="{gold}" opacity=".85"/><path d="M0 700 Q380 480 760 690 T1500 650 T1920 700 V1080H0Z" fill="{mid}"/><path d="M0 850 Q480 680 900 850 T1600 820 T1920 850 V1080H0Z" fill="{deep}"/>'
    elif k=="night":
        stars="".join(f'<circle cx="{(j*173+67)%1900}" cy="{(j*79+35)%470}" r="{2+j%3}" fill="#fff" opacity=".75"/>' for j in range(44))
        environment=stars+f'<path d="M0 760 L250 610 430 740 650 520 850 750 1080 600 1290 760 1510 540 1740 730 1920 610 V1080H0Z" fill="{deep}"/>'
    else:
        blocks=[]
        for j,x in enumerate(range(-30,2000,190)):
            h=190+(j*83%310)
            blocks.append(f'<rect x="{x}" y="{760-h}" width="145" height="{h+320}" rx="5" fill="{deep if j%2 else mid}" opacity=".85"/>'+''.join(f'<rect x="{x+18+n*34}" y="{790-h}" width="13" height="19" fill="{gold}" opacity=".6"/>' for n in range(3)))
        environment="".join(blocks)+f'<path d="M0 850H1920V1080H0Z" fill="{deep}"/>'
    # A recurring abstract human silhouette gives the scene a clear focal subject.
    px=1160+(i%3)*90
    figure=f'<ellipse cx="{px}" cy="900" rx="150" ry="28" fill="#000" opacity=".35"/><circle cx="{px}" cy="530" r="76" fill="#d7b58a"/><path d="M{px-90} 850 Q{px-110} 630 {px} 620 Q{px+110} 630 {px+90} 850Z" fill="#182638" stroke="#d7b58a" stroke-width="7"/><path d="M{px-50} 850 L{px-90} 1010 M{px+50} 850 L{px+90} 1010" stroke="#d7b58a" stroke-width="28" stroke-linecap="round"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{bg}"/><stop offset="1" stop-color="{mid}"/></linearGradient><radialGradient id="glow"><stop stop-color="{gold}" stop-opacity=".55"/><stop offset="1" stop-color="{gold}" stop-opacity="0"/></radialGradient></defs>
<rect width="1920" height="1080" fill="url(#sky)"/><circle cx="620" cy="360" r="460" fill="url(#glow)"/>{environment}{figure}
<rect width="1920" height="1080" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="3"/>
<path d="M0 0H1920V1080H0Z" fill="#020711" opacity=".16"/>
<text x="120" y="145" fill="{gold}" font-family="Arial,sans-serif" font-size="30" letter-spacing="12" font-weight="700">AIVISOR / ORIGINAL STORY</text>
<text x="120" y="925" fill="#fff" font-family="Arial,sans-serif" font-size="48" font-weight="700">{title}</text>
<rect x="120" y="960" width="520" height="5" fill="{gold}"/>
</svg>'''
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--plan",type=Path,required=True)
    a=p.parse_args()
    data=json.loads(a.plan.read_text(encoding="utf-8"))
    folder=a.plan.parent/"scenes"
    folder.mkdir(parents=True,exist_ok=True)
    for i,s in enumerate(data.get("scenes",[]),1):
        name=f"scene-{i:04d}.svg"
        (folder/name).write_text(svg_for(s,i),encoding="utf-8")
        s["visual_asset"]=f"production/scenes/{name}"
        s["asset_ready"]=True
        s["visual_kind"]="offline_original_vector_art"
        s["review_status"]="auto_generated_vector_art_needs_editorial_review"
    data.setdefault("limitations",[]).append("Scene artwork is automatically generated original SVG vector illustration, not photorealistic AI-generated imagery.")
    a.plan.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"completed","svg_scenes":len(data.get("scenes",[]))}))
if __name__=="__main__": main()
