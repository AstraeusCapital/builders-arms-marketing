"""Index the assets folder so Claude Code can see every photo and video.

Usage (from the project folder):
    python tools/index_assets.py            # indexes ./assets
    python tools/index_assets.py path/to/folder

Makes:
    assets_index.md          one line per file: type, size, length, resolution
    assets_index/*.jpg       contact sheets (12 thumbnails per sheet, labelled)
    assets_index/clips/*.jpg one strip of 6 frames per video, so you can see what's in it

Needs: Pillow, ffmpeg + ffprobe on PATH. HEIC photos need pillow-heif.
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets"
OUT = ROOT / "assets_index"
IMG = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
VID = {".mp4", ".mov", ".m4v"}
TH = 320


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        s = j["streams"][0]
        return float(j["format"]["duration"]), s["width"], s["height"]
    except Exception:
        return None, None, None


def frame(p, t, h=TH):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1",
                        "-vf", f"scale=-2:{h}", "-f", "image2pipe", "-vcodec", "png", "-"],
                       capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB") if r.stdout else None


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 18], fill=(0, 0, 0))
    d.text((4, 3), text[:48], fill=(255, 220, 80))
    return im


def main():
    if not SRC.exists():
        sys.exit(f"Folder not found: {SRC}")
    OUT.mkdir(exist_ok=True)
    (OUT / "clips").mkdir(exist_ok=True)
    files = sorted(f for f in SRC.iterdir() if f.suffix.lower() in IMG | VID)
    rows, thumbs = [], []
    for f in files:
        mb = f.stat().st_size / 1e6
        if f.suffix.lower() in IMG:
            try:
                im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            except Exception as e:
                rows.append(f"| {f.name} | photo | {mb:.1f} MB | | unreadable: {e} |")
                continue
            rows.append(f"| {f.name} | photo | {mb:.1f} MB | | {im.width}x{im.height} |")
            im.thumbnail((TH * 2, TH))
        else:
            dur, w, h = probe(f)
            rows.append(f"| {f.name} | video | {mb:.1f} MB | {dur or 0:.1f}s | {w}x{h} |")
            if not dur:
                continue
            strip = [x for x in (frame(f, dur * (k + 0.5) / 6, 200) for k in range(6)) if x]
            if strip:
                s = Image.new("RGB", (sum(x.width for x in strip), 200))
                x0 = 0
                for x in strip:
                    s.paste(x, (x0, 0)); x0 += x.width
                label(s, f"{f.name}  {dur:.1f}s").save(OUT / "clips" / f"{f.stem}.jpg", quality=80)
            im = frame(f, dur / 2) or Image.new("RGB", (TH, TH))
        thumbs.append(label(im.copy(), f.name))
        print("indexed", f.name)
    # contact sheets, 12 per sheet (4 x 3), each cell 360 x 320
    cw, ch = 360, 320
    for n in range(0, len(thumbs), 12):
        sheet = Image.new("RGB", (cw * 4, ch * 3), (20, 20, 20))
        for k, t in enumerate(thumbs[n:n + 12]):
            t.thumbnail((cw - 6, ch - 6))
            sheet.paste(t, ((k % 4) * cw + 3, (k // 4) * ch + 3))
        sheet.save(OUT / f"sheet_{n // 12 + 1:02d}.jpg", quality=82)
    md = ["# Assets index", "", f"Folder: `{SRC}`  |  {len(files)} files", "",
          "Contact sheets: `assets_index/sheet_XX.jpg`. Per-video frame strips: `assets_index/clips/<name>.jpg`.", "",
          "| File | Type | Size | Length | Resolution |", "|---|---|---|---|---|"] + rows
    (ROOT / "assets_index.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nDone: {len(files)} files -> assets_index.md and {OUT}")


if __name__ == "__main__":
    main()
