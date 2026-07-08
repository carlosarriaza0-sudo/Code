# Quality Custom Prints — Website

A complete redesign of qualitycustomprints.com. One self-contained file
(`index.html`) — no build step, no dependencies, no backend required.
Upload it anywhere that serves static files and it works.

## What's on the site

| Menu item | What it does |
|---|---|
| **Home** | Hero, services (embroidery / screen print / DTG), how-it-works, catalog teaser |
| **Customize** | Interactive builder: pick a blank (tees, hoodies, crews, snapbacks, dad hats, beanies), colorway, decoration method, placement, quantity — with a live garment mockup and ballpark price — then submit a quote request |
| **Catalog** | Your in-house blank apparel & hats with specs, colors and prices |
| **The Archive** | Resale pieces from your personal collection, plus a "sell us a piece" submission form |
| **Reviews** | Aggregate score, review cards, and a leave-a-review form with star rating |
| **Contact** | General inquiry form + direct email / Instagram |

## Before you launch — 3 quick edits

All site settings live in the `CONFIG` object near the top of the
`<script>` block in `index.html`:

1. **`BUSINESS_EMAIL`** — currently set to your Gmail. Swap to your
   business email if you have one. All form submissions go here.
2. **`INSTAGRAM`** — currently a guess (`qualitycustomprints`). Set your
   real handle.
3. **`FORM_ENDPOINT`** (optional but recommended) — out of the box, forms
   open the visitor's email app pre-filled (works with zero setup). For a
   smoother experience where submissions land straight in your inbox:
   - Go to [formspree.io](https://formspree.io) (free tier is fine), create
     a form pointing at your email, and paste the endpoint URL here, e.g.
     `FORM_ENDPOINT: "https://formspree.io/f/abcd1234"`.

## Content you should replace with your real stuff

Everything is data-driven — edit the arrays in the `<script>` block:

- **`CATALOG`** — your actual blanks: names, fabric specs, prices, colors.
- **`ARCHIVE`** — the sample resale pieces are **placeholders**. Replace
  with your real inventory (name, era, size, condition, price, and
  `status`: `"available"`, `"hold"`, or `"sold"`).
- **`SEED_REVIEWS`** — the sample reviews are **placeholders**. Replace
  with real customer reviews. Visitor-submitted reviews are emailed to you
  (via the form channel) so you can add the good ones here — they also
  show instantly in that visitor's own browser.
- **`GARMENTS` / `METHODS` / `QTY_BREAKS`** — the customizer's pricing.
  Tune base prices, per-piece decoration adders, and quantity discounts to
  match your real rates. Estimates are labeled "ballpark" on the site.

Product images are clean SVG line-art mockups so the site ships with zero
photo dependencies. When you have real product photography, you can swap
the `product-art` blocks for `<img>` tags.

## Deploying

Any of these work — it's a single static file:

- **GitHub Pages**: Settings → Pages → deploy from this branch, folder
  `/website` (or copy `index.html` to the repo root of a dedicated repo).
- **Netlify / Vercel / Cloudflare Pages**: drag-and-drop the `website`
  folder.
- **Your current host**: upload `index.html` over the existing site.

Then point the `qualitycustomprints.com` domain at wherever you deployed.

## Notes

- Fonts load from Google Fonts (Anton + Archivo) with solid system
  fallbacks if the CDN is unreachable.
- Navigation uses hash routes (`#/customize`, `#/catalog`, …) so every
  section is directly linkable — e.g. put
  `qualitycustomprints.com/#/customize` in your Instagram bio.
- No cookies, no trackers, no personal data stored server-side. Visitor
  reviews persist only in the visitor's own browser (localStorage) until
  you publish them in `SEED_REVIEWS`.
