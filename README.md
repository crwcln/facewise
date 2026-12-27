# Facewise

A skincare web app that lives on a bathroom shelf. Answer a few questions, take one photo in the mirror, and get a short morning and night routine with real products, prices and a reason for each one.

Your answers and photos stay in your browser. There is no server and no tracking.

## Run it

It is plain HTML, CSS and JavaScript, so any static server works.

```sh
cd site
python3 -m http.server 8000
```

Then open http://localhost:8000. The camera needs `localhost` or HTTPS.

## Put it online

`site/` is the whole website. On EdgeOne Pages, Vercel, Netlify or GitHub Pages, set the output folder to `site` and leave the build command empty.

The photo check and the chat use Claude through `window.claude`, which only exists when the page is opened inside Claude. On your own domain the app still works: the photo step asks "What do you see?" instead, and the chat says it isn't available. To turn them on there, add a small server function that calls the Claude API with your key, and point `claudeReady()` in `site/app.js` at it. Never put an API key in `site/`.

## What's in here

| Folder | What it holds |
| --- | --- |
| `site/` | The website: markup, styles, app logic, pictures |
| `render/` | Blender scripts for the room, the bottles and the mascot |
| `catalog/` | Scripts that turn product data into the list the app picks from |
| `qa/` | Browser tests: full click-through, screen sizes, edge cases, picker checks |
| `build.py` | Packs the site into one page for Claude |

Pictures are rendered with `pip install bpy` (Blender as a Python package). The product list is built with `cd catalog && python3 mk_checked.py && python3 build.py` and saved as `site/products.json` and `site/labels.json`. The bottles are our own generic designs in the right kind of container, not copies of each brand's packaging.

`python3 render/scene.py am 220 56 out.png` draws the morning room.

## Not medical advice

Facewise helps you choose products. It doesn't diagnose anything. For anything painful, spreading or changing, see a doctor.
