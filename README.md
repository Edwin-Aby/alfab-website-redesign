<div align="center">

<a href="https://headless-kajtrykicim-infoalfabcreations-1412.wix-site-host.com"><img src="assets/share/home.jpg" alt="ALFAB: Creations, and Marketing &amp; Sales" width="100%"></a>

# Alfab

**The website of Alfab, a construction and cladding group in Kochi, Kerala.**

[**View the live site**](https://headless-kajtrykicim-infoalfabcreations-1412.wix-site-host.com) &nbsp;·&nbsp; [Creations](https://headless-kajtrykicim-infoalfabcreations-1412.wix-site-host.com/creations.html) &nbsp;·&nbsp; [Marketing & Sales](https://headless-kajtrykicim-infoalfabcreations-1412.wix-site-host.com/marketing.html)

![HTML5](https://img.shields.io/badge/HTML5-a5481a?style=flat-square&logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-a5481a?style=flat-square)
![JavaScript](https://img.shields.io/badge/JavaScript-b02510?style=flat-square&logo=javascript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3-b02510?style=flat-square&logo=python&logoColor=white)
![Hosted on Wix Headless](https://img.shields.io/badge/Hosted_on-Wix_Headless-3b1c0f?style=flat-square)

</div>

## Overview

Alfab is two companies under one name, and the site gives each its own page and colour:

| Company | What it does | Theme |
| --- | --- | --- |
| **Alfab Creations LLP** | Construction, fabrication, facade design and interiors | Rust |
| **Alfab Marketing & Sales Pvt. Ltd.** | Cladding, ceiling, flooring and roofing materials | Red |

It is plain HTML, CSS and JavaScript, designed for phones first. There is no framework and nothing to install to build the pages.

## Highlights

- **A building that goes up as you scroll.** Concrete frame, steelwork, facade and lit interiors, rendered in 3D and revealed floor by floor.
- **Try it on.** Visitors clad a 3D building in eight outdoor materials, or mix walls, ceiling and floor in a room.
- **Searchable project list.** Finished projects, filtered by type or searched by name, place or client.
- **Product catalogue.** Filters, photos, benefits and uses, with the full brochure to download.
- **Direct enquiries.** Forms open WhatsApp or email, addressed to the right team.

<table>
  <tr>
    <td width="50%"><img src="docs/creations.webp" alt="Creations page: the facade going up on a tower"></td>
    <td width="50%"><img src="docs/marketing.webp" alt="Marketing &amp; Sales page: the material picker"></td>
  </tr>
  <tr>
    <td align="center"><sub>Creations: the scroll-built tower</sub></td>
    <td align="center"><sub>Marketing & Sales: the material picker</sub></td>
  </tr>
</table>

<p align="center"><img src="docs/mobile.webp" alt="Home, Creations and Marketing &amp; Sales on a phone" width="760"></p>

## Performance

- Styles are written into each page, so a page can show after a single request.
- The next page starts loading as soon as a visitor touches its link, in browsers that support it.
- 3D scenes are rendered in advance. Phones download finished pictures, in smaller copies.
- Google Maps loads only after a tap, and is removed again when it is far off screen.
- Animations pause off screen and respect the visitor's reduced-motion setting.

## Getting started

You need Python 3.

```bash
git clone https://github.com/Edwin-Aby/alfab-website-redesign.git
cd alfab-website-redesign
python3 build/build.py        # writes index.html, creations.html and marketing.html
python3 -m http.server 8000   # then open http://localhost:8000
```

The three HTML pages are generated, so they are not kept in git. Edit the files in `build/`, not the pages.

## Project structure

```text
├── assets/
│   ├── site.css, site.js          Shared design, menu, forms and map
│   ├── creations.css, .js         Scroll-built tower, project search
│   ├── marketing.css, .js         Material picker, product filters and pop-ups
│   ├── facade/  room/  tower/     Rendered 3D pictures and textures
│   ├── photos/  products/  img/   Photos and logos
│   └── share/                     Preview pictures for shared links
├── build/
│   ├── build.py                   Page text, contact details and page generator
│   ├── projects.py, products.py   Projects, machinery, products and customers
│   ├── facade3d.py, tower.py      3D renders
│   └── small.py, textures.py, share.py   Image preparation
└── docs/                          Screenshots for this README
```

## Updating the site

Run `python3 build/build.py` after any change to text, data or styles.

| To change | Edit |
| --- | --- |
| Page text, menus | `build/build.py` |
| Phone numbers, emails | `CONTACT` in `build/build.py`, and `assets/site.js` |
| Projects and machinery | `build/projects.py` |
| Products and customers | `build/products.py`, with photos in `assets/products/` |
| Brochure | Replace `assets/alfab-marketing-brochure-2026.pdf`, keeping the name |
| Map location | `MAPQ` in `build/build.py` |
| Site address | `SITE` in `build/build.py` |

After adding or replacing a photo, run `python3 build/small.py` to make the phone copies (needs `pillow`).

<details>
<summary><b>Rendering the 3D pictures again</b></summary>

<br>

Only needed when a building or material changes. The renders use [Mitsuba 3](https://www.mitsuba-renderer.org).

```bash
pip install mitsuba numpy pillow

# Material picker
python3 build/facade3d.py renders/facade
python3 build/small.py renders/facade

# Scroll-built tower
python3 build/tower.py renders/tower
python3 build/small.py tower renders/tower

# Pictures for shared links (also needs Node.js with Playwright)
python3 build/share.py renders/tower renders/facade
```

`small.py tower` prints the tower's position. Copy it to the `.ly img` rule in `assets/creations.css`. If rendering is slow or fails to start, set `DRJIT_LIBLLVM_PATH` to your LLVM library.

</details>

## Publishing

The site is hosted on Wix Headless. Upload the three generated pages and the `assets/` folder. Pushing to this repository does not update the live site.

This repository is public. Keep project costs, unannounced jobs, keys and passwords out of it.

## Credits

Designed by **Edwin Aby**. Typeface: [Urbanist](https://github.com/coreyhu/Urbanist), under the SIL Open Font License.

© 2026 Alfab. All rights reserved. The Alfab names, logos, photos and brochure belong to Alfab, and product names belong to their owners.
