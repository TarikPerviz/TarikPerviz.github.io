# tarikperviz.github.io

Personal site and résumé of Tarik Perviz. Plain HTML, CSS and one small script. There is no build step.

- `index.html` is the front page and `resume/index.html` the résumé. Its print styles make the PDF.
- `assets/js/line.js` runs the production line at the top of the front page.
- `resume.html` sends the old address on to the new one.
- `scripts/render.sh` makes the résumé PDF, the social preview and the icons again. Run it after changing the résumé. It stops when the PDF's text doesn't follow the order of the page.

Preview it:

```bash
python3 -m http.server 4173 --bind 127.0.0.1
```

Then open http://127.0.0.1:4173. GitHub Pages publishes whatever is on `main`.

The font is Archivo, under the [SIL Open Font License](assets/fonts/OFL.txt).
