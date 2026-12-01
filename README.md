# Arash Astanboos · portfolio site

Static site: plain HTML, CSS and JS. No framework, no build tools needed to host it.

## Look at it locally
Open `index.html` in a browser, or run `python3 -m http.server` in this folder and open http://localhost:8000.

## Edit content
All text lives in `build.py` (person, projects, experience, skills). Edit it, then run `python3 build.py`,
which rewrites `index.html` and `projects/*.html`.

- Screenshots: put files in `assets/img/<project>/` and list them in that project's `shots`.
- Trailer: set `youtube` to the video id, or `video` to a file such as `assets/video/trailer.mp4`.
- Photo and CV download: set `photo` and `cv_pdf` in `PERSON`.
- Lines marked TODO are facts still to fill in.

## Publish on GitHub Pages (only when you decide to)
1. Create a public repository named `arash9675.github.io`.
2. Upload the contents of this folder (not the folder itself) to `main`.
3. The site appears at https://arash9675.github.io within a minute or two.
