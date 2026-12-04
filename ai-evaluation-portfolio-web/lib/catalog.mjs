const root = 'https://github.com/mcgrannbiggieri-star/';
const collection = root + 'jkkj/tree/main/';
export const tracks = [
  { id: 'response', label: 'AI Response Evaluation', note: 'Rubrics, comparative judgment and written rationale' },
  { id: 'code-model', label: 'Code and Model Evaluation', note: 'Executable checks, metrics and reproducible analysis' },
  { id: 'language-search', label: 'Chinese Language and Search Quality', note: 'Intent, relevance, terminology and contextual review' },
  { id: 'annotation', label: 'Annotation Quality', note: 'Structured validation and inspectable quality records' },
];
export const projects = [
  { id: 'bilingual',
    timeline: { heading: 'Related experience · Apr–Nov 2024', detail: 'Multi-turn chatbot evaluation. Portfolio study published Aug 31, 2026.' },
    track: 'response', title: 'Bilingual response evaluation', category: 'language', tag: 'EN / ZH · EVALUATION', summary: 'Trace a response from rubric scores to pairwise preference and written rationale.', evidence: '60 prompt instances · 120 unique responses · two scoring runs', skills: 'LLM evaluation, rubric design, error analysis', url: root + 'bilingual-llm-evaluation', provenance: 'Independent AI-assisted portfolio samples with documented scoring records.', limitations: 'Two scoring runs do not establish agreement between independent human reviewers.' },
  { id: 'coco',
    timeline: { heading: 'Original project completed · 2025', detail: 'Public audit edition released Aug 31, 2026.' },
    track: 'annotation', title: 'COCO annotation quality audit', category: 'data', tag: 'PYTHON · VALIDATION', summary: 'Inspect references, required fields and bounding-box geometry in a reproducible public-data slice.', evidence: '300 images · 2,168 annotations · 77 categories', skills: 'Python, JSON, structural validation', url: root + 'coco-annotation-quality-audit', provenance: 'A documented slice of the public COCO 2017 validation annotations.', limitations: 'Structural checks cannot establish that object labels and boxes are visually correct.' },
  { id: 'regression',
    timeline: { heading: 'Original project completed · 2025', detail: 'Public benchmark edition released Aug 31, 2026.' },
    track: 'code-model', title: 'Regression model benchmark', category: 'data', tag: 'PYTHON · MODEL TESTING', summary: 'Compare baselines and regressors using training-only cross-validation and a held-out test set.', evidence: '20,640 rows · eight features · fixed split', skills: 'Python, scikit-learn, cross-validation', url: root + 'regression-model-benchmark', provenance: 'Independent benchmark using the public California Housing dataset.', limitations: 'Held-out scores describe this dataset and split, not production business impact.' },
  { id: 'code',
    timeline: { heading: 'Related experience · Apr–Nov 2024', detail: 'Python code evaluation. Portfolio benchmark created Sep 9, 2026.' },
    track: 'code-model', title: 'Code evaluation benchmark', category: 'engineering', tag: 'PYTHON · CODE REVIEW', summary: 'Inspect candidate implementations against explicit requirements, edge cases and failure reasons.', evidence: 'Constructed candidates · executable checks · review records', skills: 'Python, testing, debugging, code evaluation', url: collection + 'ai-code-evaluation-benchmark', provenance: 'New AI-assisted illustrative fixtures created in September 2026.', limitations: 'Intentionally constructed candidates are not measured outputs from deployed AI models.' },
  { id: 'engineering-simulation',
    timeline: { heading: 'Agent pilot completed · Dec 3, 2026', detail: 'Cases and Agent trial records published the same day.' },
    track: 'code-model', title: 'Engineering Simulation and Agent Evaluation', category: 'engineering', tag: 'PYTHON · SIMULATION', summary: 'Inspect RC tolerance design and DC motor PI tuning through executable specifications.', evidence: 'Two simulation cases · six scored Agent submissions · reproducible plots', skills: 'Python, circuit simulation, control systems, agent evaluation', url: collection + 'engineering-simulation', provenance: 'Authored simulations and six fresh Codex sessions.', limitations: 'The grading covers the specified simulation cases and assumptions.' },
  { id: 'search',
    timeline: { heading: 'Case authored · Sep 9, 2026', detail: 'Portfolio case published Sep 10, 2026.' },
    track: 'language-search', title: 'Chinese search relevance', category: 'language', tag: 'ZH · SEARCH QUALITY', summary: 'Connect query intent, candidate relevance and ranking quality with inspectable judgments.', evidence: 'Synthetic queries · graded relevance · lexical baseline', skills: 'Chinese, search evaluation, nDCG', url: collection + 'chinese-search-relevance-evaluation', provenance: 'New AI-assisted synthetic queries and authored judgments from September 2026.', limitations: 'Authored relevance judgments are illustrative and not independent human gold labels.' },
  { id: 'localization',
    timeline: { heading: 'Related experience · Apr–Nov 2025', detail: 'Training-data annotation QA. Portfolio case authored Sep 9, 2026.' },
    track: 'language-search', title: 'Mandarin localization QA', category: 'language', tag: 'ZH · LANGUAGE QUALITY', summary: 'Follow terminology, intent and localization issues through labeled examples and suggested revisions.', evidence: 'Original examples · glossary · auditable corrections', skills: 'Chinese, localization, annotation, terminology', url: collection + 'mandarin-annotation-localization-qa', provenance: 'New AI-assisted synthetic examples created in September 2026.', limitations: 'Mechanical checks cover defined rules and cannot replace contextual language review.' },
];
/** @param {typeof projects} items @param {string} category @param {string} query */
export function filterProjects(items, category = 'all', query = '') {
  const needle = query.trim().toLocaleLowerCase();
  return items.filter(p => (category === 'all' || p.category === category) &&
    `${p.title} ${p.summary} ${p.skills}`.toLocaleLowerCase().includes(needle));
}
/** @param {string} choice */
export function evaluateChoice(choice) {
  if (!['A', 'B'].includes(choice)) throw new Error('Unknown candidate');
  return choice === 'B'
    ? { accepted: true, reason: 'B preserves the denominator: 84 accepted + 16 requiring rework = 100 reviewed. It does not equate acceptance with independently verified accuracy.' }
    : { accepted: false, reason: 'A turns 84 accepted items out of 100 reviewed into a claim of 100% accuracy. The source does not support that conclusion.' };
}
