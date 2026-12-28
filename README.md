# Alfab website

Live on Wix Headless. Three pages, plain HTML/CSS/JS, designed for phones first.

- `build/projects.py`: every finished project and machine. Edit here to add a project.
- `build/products.py`: every product, the extras and the customer list. Photos are in `assets/products/`, named by the product's key.
- `assets/alfab-marketing-brochure-2026.pdf`: the download. Replace this file (same name) when there is a new brochure.
- `build/build.py`: page text, menus, contact details. Run `python3 build/build.py` to regenerate the pages.
- `assets/site.css`, `assets/site.js`: shared design, menu, forms, phone numbers per branch.
- `assets/creations.*`: the building that rises on scroll, project search.
- `assets/marketing.*`: the facade material picker, brand filter and pop-up.
- `build/facade3d.py`: the 3D building. Renders one picture per outside material (needs `pip install mitsuba`; set `DRJIT_LIBLLVM_PATH` for speed). Then `python3 build/small.py FOLDER` puts them in `assets/facade/`.
- `build/tower.py`: the building that goes up on the Creations page (frame, steel, done, night). Same setup. Then `python3 build/small.py tower FOLDER` puts the pictures in `assets/tower/` and prints where they sit (the `.ly img` line in `creations.css`).
- `build/share.py`: the pictures shown when a link is shared (`assets/share/`). Their address uses `SITE` in `build/build.py`: change it when alfab.in is connected.
- `build/small.py`: makes the lighter phone copies of photos in the `s/` folders. Run it after adding or changing a photo.
- `assets/photos/`: photos from the brochure, ready for web.

Publish the three pages and `assets/` (not `build/`).
- Office map: `MAPQ` in `build/build.py` is the place the map shows on every page (Dream Chalet). Google's map only loads after a tap (`.map` in `site.js`), to keep pages light.
- Google details: `facts()` in `build/build.py` writes the company names, address, phones and hours for search engines. They come from `CONTACT`, so change numbers there and in `site.js`.
- The style files are written into each page by `build/build.py`, so pages show faster. After changing any `.css` file, run `python3 build/build.py` and publish the three pages.

- The three `.html` pages are made by `build/build.py` and are not kept in git. Run it once after cloning, then open `index.html` through a local server (`python3 -m http.server`).
- This repository is public: do not add project costs, unannounced jobs, keys or passwords.
