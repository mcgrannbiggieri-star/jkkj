# AI Evaluation & Engineering Portfolio — 2026 Public Edition

A responsive React / Next.js / TypeScript presentation layer for seven inspectable case studies across AI response evaluation, code and model evaluation, Chinese language and search quality, and annotation QA.

**Public portfolio:** https://mcgrannbiggieri-star.github.io/jkkj/

![Actual built page preview](artifacts/page-preview.png)

**Origin:** This edition was created with AI assistance on 2026-09-09. It adapts the structure, palette and interactive-review idea of an existing personal portfolio into a standalone source project. It is not an archive of a 2023–2025 implementation, an employer deliverable, or an exact export of the deployed website.

## What to inspect

- `app/page.tsx`: responsive project catalog, combined category/text filtering, empty-state recovery and interactive review feedback.
- `lib/catalog.mjs`: explicit project evidence, limits and deterministic decision logic.
- `app/globals.css`: original-portfolio-inspired ink/teal editorial design, keyboard focus, mobile layouts and reduced-motion support.
- `tests/catalog.test.mjs`: project identity/link constraints, filter combinations and both review decisions.
- `scripts/check-page.mjs`: checks the actual exported HTML for required content and stale/private references.

## Run from this directory

Requires Node.js 22.13+ and npm. No API key or database is needed.

```sh
npm install
npm test
npm run build
npm run check:page
npm run dev
```

The build produces a static `out/` directory suitable for a static web server. `npm run dev` opens a local development server at its printed address; it does not publish a site. With `output: 'export'`, serve `out/` using a static server rather than `next start`.

## Review exercise

The source record deliberately distinguishes acceptance from independently measured accuracy: 84 accepted + 16 requiring rework = 100 reviewed. Candidate B preserves that denominator; candidate A invents a 100% accuracy claim. The record and candidate statements are newly constructed teaching examples, not model outputs or historical reviewer records.

## Evidence boundary

The site links seven independent projects. Each linked project has its own methods and limitations. Synthetic examples are explicitly identified. The source excludes original private deployment configuration, contact details, downloadable resumes, workbooks and unverified employment histories. Public source publication dates do not establish when an earlier private project was created.

Automated checks cover deterministic behavior and rendered content. They do not constitute a full assistive-technology, cross-browser or usability audit.
