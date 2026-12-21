# Hadi Montazeran, portfolio

Bilingual portfolio on GitHub Pages: English at `/`, Persian at `/fa/`. Plain HTML, CSS and JavaScript.

**Edit the pages in `src/`, not in the root or `fa/`.** Then run:

    python tools/build.py

and commit everything. The script needs only Python's standard library.

## Adding screenshots

1. Put the images in `assets/shots/` (WebP or PNG, with no real client data).
2. List them in `src/shots.json`:

       "judicial-efiling": [
         {"file": "bot-1.webp", "en": "The client's first message", "fa": "اولین پیام مشتری"}
       ]

3. For the demo video on the home page: `"home_video": {"file": "demo.mp4", "poster": "demo.webp"}`
4. Run the build. The gallery stays hidden while its list is empty.

## Publishing

Settings → Pages → Deploy from a branch → `main` / root.
