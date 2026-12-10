# Fabio Sartori — photography website

Static site (plain HTML/CSS/JS, no build tools needed to host it). Everything to publish is in `site/`.

```
site/
  index.html  portfolio.html  awards.html  about.html  contact.html   English
  it/  (same five pages)                                               Italian
  css/style.css
  js/main.js        gallery, filters, lightbox, slideshow
  js/photos.js      GENERATED list of photos (don't edit by hand)
  img/              GENERATED WebP images (<id>-s.webp ~900px, <id>-l.webp ~2000px)
scripts/build_images.py   photo list + image resizing
```

## Preview locally

```bash
python3 -m http.server 8765 --directory site
```

Then open http://localhost:8765

## Add / change / replace photos

1. Edit the `PHOTOS` list in `scripts/build_images.py`
   (id, source file, title, subtitle, category, year, award note, featured).
   Categories: `macro`, `night`, `geo`, `land`, `street`.
2. To replace a low-res Instagram image with a high-res one, change only its source path
   and delete the old `site/img/<id>-*.webp` files (existing outputs are skipped).
3. Run `python3 scripts/build_images.py`.

## Two languages

- Each page exists twice: `site/<page>.html` (English) and `site/it/<page>.html` (Italian).
  When you change text, change it in both files.
- The EN / IT switch in the header links each page to its translation. The visitor's choice is remembered;
  on a first visit to the English home page, a browser set to Italian is sent to the Italian site.
- Photo subtitles and award notes in Italian are in the `IT` dictionary in `scripts/build_images.py`;
  gallery labels and series descriptions are at the top of `site/js/main.js`.

## Before going live

- Have Fabio check the biography facts (see list in the conversation / about.html).

## Hosting

The site is published with GitHub Pages at https://fedesart.github.io/fabio-sartori-website/

`.github/workflows/pages.yml` deploys only the `site/` folder on every push to `main`
(the README, scripts and notes are not published). Deployments are listed in the repo's **Actions** tab.
