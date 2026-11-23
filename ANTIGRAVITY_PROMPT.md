# Prompt for Antigravity (copy everything below the line)

---

You are working on a static website for Dream Designs Interiors (one `index.html`, no framework, no build step). Do not redesign anything.

## GOAL
Turn the raw project photos I added in the `gallery/` folder into the website's "Homes we have delivered" section. Every photo must be upright, and every project must be named after its folder.

## HOW THE FOLDERS WORK
- `gallery/` is my raw input. Each folder that directly contains photos is ONE project. The FOLDER NAME is the project name and becomes the project title on the website. If the photos sit inside a wrapper folder such as "project photos", treat the sub-folders as the projects.
- Never edit, rename or delete anything inside `gallery/`. It is the source of truth.
- `tools/build_gallery.py` is already written. It reads `gallery/`, fixes phone (EXIF) rotation, applies manual rotations from `tools/rotations.json`, saves clean JPEGs to `assets/projects/<project-slug>/01.jpg, 02.jpg ...`, writes `projects-data.js` (index.html reads it automatically) and writes contact sheets to `tools/_review/`.
- `assets/hero/` holds the fixed site images (`slide-1.jpg` to `slide-3.jpg` for the home screen and `svc-*.jpg` for the services list). The script never touches this folder. Do not change it unless I ask.

## STEPS
1. Look inside `gallery/` and list every project folder with its photo count. Report anything odd: empty folders, non-image files, duplicate names, photos sitting directly in `gallery/` with no folder.
2. Install Pillow if needed (`pip install pillow`; for HEIC photos also `pip install pillow-heif`). Run `python tools/build_gallery.py`.
3. ORIENTATION CHECK (important). My photos are mixed: some sideways or upside down, some portrait, some landscape.
   - The script already fixes phone EXIF rotation.
   - Open every contact sheet in `tools/_review/` and look at each thumbnail. If a photo's content is sideways or upside down, add it to `tools/rotations.json` as `"<project folder name>/<original file name>": <degrees clockwise: 90, 180 or 270>`. Example: `{"Mr. Srinivasa 2BHK Flat/IMG_003.jpg": 270}`.
   - Run the script again and re-check the contact sheets. Repeat until every photo is upright. Portrait and landscape are both fine, as long as the content is upright.
   - If a project has black bars (screen-recording frames), run the script with `--trim-black`.
4. Project details. The title comes from the folder name. Do NOT invent location, size, duration or type. The script reads `info.txt` or `info.json` inside a project folder if present, and `tools/project-details.json` already holds details for five known projects (matched by name). Leave every other field blank (the cards simply hide empty details) and list the projects that still have no details so I can fill them in.
5. Order and cover. Projects are ordered by folder name (a prefix like "01 - " controls the order and is hidden from the title). The cover is the first photo unless the folder has `info.txt` with `Cover: 3`.
6. Verify in a browser. Run `python -m http.server 8000` in the project root, open http://localhost:8000 and scroll to "Homes we have delivered". Check that:
   - there is one dark project card per project, with the cover photo, a type tag, the title, location and the right photo count
   - tapping a card opens the full-screen viewer with ALL of that project's photos, upright, in order, with thumbnails, arrows and swipe, and no broken images
   - the browser console has no errors and the Network tab shows no 404s
   - it still looks right on a phone-size viewport (390 px wide) and on desktop
   Take screenshots of the work section and of two project viewers.
7. Finally run `python tools/build_gallery.py --clean` to delete the old unused folders in `assets/projects/` that are not listed in `projects-data.js`. Keep `assets/logo` and `assets/hero`.

## RULES
- Only touch: `gallery/` (read only), `assets/projects/`, `projects-data.js` and `tools/`. Do not edit `index.html`, the styles, the animations or any other section.
- No new libraries or build tools. Everything must keep working from a plain static server.
- If something is unclear, ask me before guessing.

## REPORT BACK
A table with: project name, photo count, rotations applied, details found or missing, and any warnings.
