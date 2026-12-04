import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const html = readFileSync(new URL('../out/index.html', import.meta.url), 'utf8');
for (const phrase of ['2026 PUBLIC EDITION','Explore seven case studies','Seven case studies. Four connected disciplines.','AI Response Evaluation','Code and Model Evaluation','Chinese Language and Search Quality','Annotation Quality','Bilingual response evaluation','COCO annotation quality audit','Regression model benchmark','Code evaluation benchmark','Chinese search relevance','Mandarin localization QA','Engineering Simulation and Agent Evaluation','https://github.com/mcgrannbiggieri-star/jkkj/tree/main/engineering-simulation','100 items were reviewed','PUBLIC PORTFOLIO · TIMELINE BY PROJECT']) assert.ok(html.includes(phrase), `Missing rendered content: ${phrase}`);
assert.equal((html.match(/class="project-timeline"/g) ?? []).length, 7, 'Every project card needs a visible timeline.');
assert.ok(html.includes('Skip to content'));
assert.ok(html.includes('aria-live="polite"'));
for(const forbidden of ['mailto:', 'tel:', '2023-Present', '/downloads/']) assert.ok(!html.includes(forbidden), `Unexpected private or stale content: ${forbidden}`);
console.log('Built page verified: seven projects, review source, disclosures and accessibility hooks.');
