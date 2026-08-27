# Liquid Audit AI

A static, client-side bank-statement auditing tool. Reads PDF/XLSX/CSV bank
statements in the browser and auto-categorizes transactions using a Naive
Bayes model trained offline and embedded directly in `app.html` — no backend
required.

## App flow

```
index.html  →  logo.html (iframe, animated intro)  →  login.html  →  app.html
```

- **index.html** — splash screen, auto-advances to `login.html` after a short
  intro animation (or click "Continue").
- **logo.html** — animated SVG logo, loaded inside `index.html` via an
  `<iframe>`. Can also run standalone.
- **login.html** — login screen, links to `app.html`.
- **app.html** — the main application. Parses statements with `pdf.js` and
  `xlsx.js`, renders charts with `Chart.js`, and classifies each transaction
  using the trained model (embedded inline as JSON in the page).

All pages are static HTML/CSS/JS and reference each other by relative path,
so the site can be served as-is (GitHub Pages, Netlify, S3, etc.) with no
build step.

## Deploying to GitHub Pages

1. Push this repo to GitHub.
2. In the repo settings, enable **GitHub Pages** for the root of the default
   branch (or `/docs` if you move the site files there).
3. `index.html` will be served at the repo's Pages URL.

## Model training (`training/`)

The classifier embedded in `app.html` was trained offline with scikit-learn
and exported to pure JSON (vocabulary + log-probabilities) so the browser can
run inference with plain JavaScript — no ML runtime needed client-side.

- **gen_dataset.py** — generates a synthetic dataset of ~4,600 labelled bank
  transaction descriptions across 21 categories (salary, rent, medical,
  transport, bank charges, etc.), with realistic UPI/NEFT/IMPS formatting and
  injected noise (typos, truncation, casing, filler tokens).
- **train_model.py** — trains a `MultinomialNB` classifier on the generated
  dataset (75/25 train/test split), evaluates it, and exports the model
  (class priors, per-feature log-probabilities, vocabulary) as JSON for
  JS-side inference.
- **training_report.txt** — held-out accuracy and per-class precision/recall
  from the last training run (86% overall accuracy, 21 classes).

To retrain:

```bash
pip install scikit-learn numpy
python training/gen_dataset.py     # writes txn_dataset.json
python training/train_model.py     # writes txn_model.json + prints report
```

Then re-embed the resulting `txn_model.json` contents into `app.html`.

## Tech stack

- Vanilla HTML/CSS/JS (no framework, no build step)
- [pdf.js](https://mozilla.github.io/pdf.js/) — PDF statement parsing
- [SheetJS (xlsx.js)](https://sheetjs.com/) — Excel/CSV statement parsing
- [Chart.js](https://www.chartjs.org/) — in-app charts
- scikit-learn (offline, training only) — Multinomial Naive Bayes classifier
