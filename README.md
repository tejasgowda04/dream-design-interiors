# Dream Designs Interiors website (dark theme)

Open `index.html` in a browser, or run `python -m http.server 8000` and open http://localhost:8000.

## Folders
- `assets/logo/` the client logo
- `assets/hero/` fixed site images: `slide-1.jpg` to `slide-3.jpg` (home screen slideshow) and `svc-design.jpg`, `svc-build.jpg`, `svc-deliver.jpg` (services list)
- `assets/projects/` the project photos, one folder per project
- `gallery/` raw photos from the client (each project in its own folder; the folder name is the project name)
- `tools/build_gallery.py` builds the gallery, see below
- `projects-data.js` filled in by the script (empty until it is run)
- `ANTIGRAVITY_PROMPT.md` a ready prompt for Antigravity

## Adding projects
1. Put the raw photos in `gallery/<Project Name>/`.
2. Run `python tools/build_gallery.py`. It fixes rotation, writes clean JPEGs to `assets/projects/` and fills `projects-data.js`, which the site reads automatically.
3. Check `tools/_review/`. If a photo is sideways, add it to `tools/rotations.json`, for example `{"Project Name/IMG_003.jpg": 270}` (degrees clockwise), and run again.

## Changing things
- Reviews: in `index.html` search for `const REVIEWS=[` and replace the sample reviews with real ones.
- Services, steps, FAQ and contact details are plain HTML in `index.html`.
- The slideshow photos are only about 800 px wide. Replace them with the client's original high-resolution photos under the same names for a sharper home screen.
