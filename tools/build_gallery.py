#!/usr/bin/env python3
"""
Build the website gallery from the raw project folders.

  python tools/build_gallery.py                 (uses ./gallery)
  python tools/build_gallery.py --src "path"    (another input folder)

What it does
  1. Finds every folder that directly contains photos. The FOLDER NAME is the project name.
  2. Fixes phone rotation (EXIF) and applies any manual rotations from tools/rotations.json.
  3. Saves clean, resized JPEGs as assets/projects/<project-slug>/01.jpg, 02.jpg ...
  4. Writes projects-data.js, which index.html reads automatically.
  5. Writes contact sheets to tools/_review/ so you can check every photo is upright.

Needs Python 3 and Pillow:  pip install pillow
"""
import argparse, json, os, re, shutil, sys, unicodedata
from pathlib import Path
from PIL import Image, ImageOps, ImageChops, ImageDraw

IMG = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff'}
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    IMG.add('.heic')
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'


def natural(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', str(s))]


def slugify(name):
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-').lower()
    return s or 'project'


def clean_title(folder_name):
    t = re.sub(r'^\s*\d+\s*[-_.)]\s*', '', folder_name)   # drop "01 - " style prefixes
    t = t.replace('_', ' ').replace('-', ' ').strip()
    words = [w.capitalize() for w in t.split()]
    title = ' '.join(words)
    title = re.sub(r'\b2bhk\b', '2BHK', title, flags=re.I)
    title = re.sub(r'\b3bhk\b', '3BHK', title, flags=re.I)
    title = re.sub(r'\b4bhk\b', '4BHK', title, flags=re.I)
    title = re.sub(r'\b1bhk\b', '1BHK', title, flags=re.I)
    return title or folder_name


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding='utf8'))
    except Exception:
        return default


def read_info(folder):
    """Optional details inside a project folder: info.json or info.txt (Key: value lines)."""
    info = {}
    j = folder / 'info.json'
    if j.exists():
        info.update(load_json(j, {}))
    t = folder / 'info.txt'
    if t.exists():
        for line in t.read_text(encoding='utf8', errors='ignore').splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                info[k.strip().lower()] = v.strip()
    keymap = {'type': 'ty', 'location': 'l', 'scope': 'sc', 'size': 's', 'duration': 'd',
              'ty': 'ty', 'l': 'l', 'sc': 'sc', 's': 's', 'd': 'd', 'title': 't', 't': 't', 'cover': 'cover'}
    return {keymap[k]: v for k, v in info.items() if k in keymap and v}


def known_details(slug, details):
    for d in details:
        if all(m in slug for m in d.get('match', [])):
            return {k: v for k, v in d.items() if k != 'match'}
    return {}


def find_projects(src):
    out = []
    for dp, dn, fn in os.walk(src):
        dn[:] = sorted([d for d in dn if not d.startswith('.') and not d.startswith('_')], key=natural)
        files = [f for f in fn if Path(f).suffix.lower() in IMG and not f.startswith('.')]
        if files and Path(dp) != src:
            out.append(Path(dp))
    return sorted(out, key=lambda p: natural(str(p.relative_to(src))))


def trim_black(im, thr=18):
    bg = Image.new('RGB', im.size, (0, 0, 0))
    diff = ImageChops.difference(im, bg).convert('L').point(lambda v: 255 if v > thr else 0)
    box = diff.getbbox()
    return im.crop(box) if box and (box[2] - box[0]) > im.width * .5 and (box[3] - box[1]) > im.height * .5 else im


def process(path, rot_deg, maxpx, trim):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)            # phone photos stored sideways
    if rot_deg:
        im = im.rotate(-rot_deg, expand=True)   # clockwise degrees
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGB', im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert('RGB')
    if trim:
        im = trim_black(im)
    if max(im.size) > maxpx:
        im.thumbnail((maxpx, maxpx), Image.LANCZOS)
    return im


def safe_rmtree(p):
    import stat
    p = Path(p)
    if not p.exists():
        return
    for root, dirs, files in os.walk(p, topdown=False):
        for f in files:
            fp = os.path.join(root, f)
            try:
                os.chmod(fp, stat.S_IWRITE)
                os.unlink(fp)
            except Exception:
                pass
        for d in dirs:
            dp = os.path.join(root, d)
            try:
                os.chmod(dp, stat.S_IWRITE)
                os.rmdir(dp)
            except Exception:
                pass
    try:
        os.chmod(p, stat.S_IWRITE)
        os.rmdir(p)
    except Exception:
        pass


def contact_sheet(items, title, dest):
    cols, tw, th = 5, 230, 190
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (tw + 10) + 10, rows * (th + 30) + 40), (30, 30, 32))
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), title, fill=(236, 210, 154))
    for i, (num, orig, im) in enumerate(items):
        t = im.copy()
        t.thumbnail((tw, th))
        x = 10 + (i % cols) * (tw + 10)
        y = 40 + (i // cols) * (th + 30)
        sheet.paste(t, (x, y))
        d.text((x, y + th + 4), f'{num:02d}  {orig[:34]}', fill=(220, 220, 220))
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=str(ROOT / 'gallery'))
    ap.add_argument('--out', default=str(ROOT / 'assets' / 'projects'))
    ap.add_argument('--max', type=int, default=1800, help='longest side in px')
    ap.add_argument('--quality', type=int, default=82)
    ap.add_argument('--trim-black', action='store_true', help='crop black bars (video frames)')
    ap.add_argument('--clean', action='store_true', help='delete folders in the output that are not in the gallery')
    a = ap.parse_args()

    src, out = Path(a.src), Path(a.out)
    if not src.exists():
        sys.exit(f'Input folder not found: {src}')
    rotations = load_json(TOOLS / 'rotations.json', {})
    details = load_json(TOOLS / 'project-details.json', [])
    projects = find_projects(src)
    if not projects:
        sys.exit(f'No project folders with photos found inside {src}')

    manifest, used = [], set()
    review = TOOLS / '_review'
    if review.exists():
        for p in review.iterdir():
            try:
                if p.is_file():
                    p.unlink()
                elif p.is_dir():
                    shutil.rmtree(p, ignore_errors=True)
            except Exception:
                pass
    review.mkdir(parents=True, exist_ok=True)
    for idx, folder in enumerate(projects, 1):
        title = clean_title(folder.name)
        slug = slugify(title)
        while slug in used:
            slug += '-2'
        used.add(slug)
        files = sorted([f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in IMG and not f.name.startswith('.')],
                       key=lambda f: natural(f.name))
        dest = out / slug
        dest.mkdir(parents=True, exist_ok=True)
        for old in dest.glob('*'):
            if old.is_file() and re.match(r'^\d+\.(jpg|jpeg|png|webp)$', old.name, re.I):
                old.unlink()
        photos, sheet = [], []
        for n, f in enumerate(files, 1):
            key = f'{folder.name}/{f.name}'
            deg = int(rotations.get(key, rotations.get(f.name, 0)) or 0)
            try:
                im = process(f, deg, a.max, a.trim_black)
            except Exception as e:
                print(f'  ! skipped {f.name}: {e}')
                continue
            name = f'{len(photos) + 1:02d}.jpg'
            im.save(dest / name, 'JPEG', quality=a.quality, optimize=True, progressive=True)
            photos.append(name)
            sheet.append((len(photos), f.name + (f'  (rot {deg})' if deg else ''), im))
        if not photos:
            continue
        info = {'ty': '', 'l': '', 'sc': '', 's': '', 'd': ''}
        info.update(known_details(slug, details))
        info.update(read_info(folder))
        cover = info.pop('cover', None)
        if cover and re.fullmatch(r'\d+', str(cover)):
            cover = f'{int(cover):02d}.jpg'
        entry = {'n': f'{idx:02d}', 'f': slug, 't': info.pop('t', title), **info,
                 'photos': photos, 'cover': cover if cover in photos else photos[0]}
        manifest.append(entry)
        contact_sheet(sheet, f'{idx:02d}  {title}   ({len(photos)} photos)', review / f'{idx:02d}-{slug}.jpg')
        print(f'{idx:02d}  {title}  ->  assets/projects/{slug}/  ({len(photos)} photos)')

    if a.clean:
        for d in out.iterdir():
            if d.is_dir() and d.name not in used:
                safe_rmtree(d)
                print('removed old folder', d.name)
    (ROOT / 'projects-data.js').write_text(
        '/* generated by tools/build_gallery.py */\nwindow.PROJECTS_DATA=' + json.dumps(manifest, ensure_ascii=False, indent=1) + ';\n',
        encoding='utf8')
    print(f'\nDone. {len(manifest)} projects. Check the contact sheets in tools/_review/ for sideways photos.')


if __name__ == '__main__':
    main()
