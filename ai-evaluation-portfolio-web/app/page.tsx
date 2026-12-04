'use client';

import { useState } from 'react';
import { projects, tracks, filterProjects, evaluateChoice } from '../lib/catalog.mjs';

const categories = [
  ['all', 'All work'],
  ['engineering', 'Engineering'],
  ['language', 'Language'],
  ['data', 'Data quality'],
];

const trackLabels = Object.fromEntries(tracks.map((track) => [track.id, track.label]));

export default function Home() {
  const [category, setCategory] = useState('all');
  const [query, setQuery] = useState('');
  const [choice, setChoice] = useState<string | null>(null);
  const selected = filterProjects(projects, category, query);
  const decision = choice ? evaluateChoice(choice) : null;

  return <>
    <a className="skip" href="#main">Skip to content</a>
    <header>
      <a className="brand" href="#"><span>JH</span> Jinkun Huang</a>
      <nav aria-label="Main navigation"><a href="#tracks">Focus</a><a href="#projects">Projects</a><a href="#review">Review lab</a></nav>
      <a className="source" href="https://github.com/mcgrannbiggieri-star/jkkj">Evidence source ↗</a>
    </header>
    <main id="main">
      <section className="hero">
        <div>
          <p className="eyebrow">AI EVALUATION & ENGINEERING · 2026 PUBLIC EDITION</p>
          <h1>Evidence for how<br/>I <em>evaluate and build.</em></h1>
          <p className="intro">A professional portfolio consolidated and published in 2026 to demonstrate evaluation and engineering methods developed through project-based work since 2023.</p>
          <p className="boundary">All public examples use synthetic, constructed, or public data and do not disclose client materials.</p>
          <div className="actions"><a className="button" href="#projects">Explore seven case studies ↓</a><a href="#method">How to read the evidence ↗</a></div>
          <p className="edition">PUBLIC PORTFOLIO · TIMELINE BY PROJECT</p>
        </div>
        <aside className="evidence-map" aria-label="Evaluation workflow">
          <p>FROM QUESTION TO RECORD</p>
          {[
            ['01', 'Define', 'Requirements & rubric'],
            ['02', 'Evaluate', 'Tests & structured judgments'],
            ['03', 'Inspect', 'Failures & limitations'],
            ['04', 'Explain', 'Evidence & review rationale'],
          ].map(([number, title, detail]) => <div className="map-row" key={number}><span>{number}</span><div><strong>{title}</strong><small>{detail}</small></div><b aria-hidden="true">↗</b></div>)}
          <p className="map-note">A score is useful when its denominator, method and limits are visible.</p>
        </aside>
      </section>

      <section className="tracks" id="tracks" aria-labelledby="tracks-title">
        <div className="section-title"><div><p className="eyebrow">01 / PROFESSIONAL FOCUS</p><h2 id="tracks-title">Seven case studies. Four connected disciplines.</h2></div><p>The portfolio site is the viewing layer. Each case study links to its own inspectable evidence.</p></div>
        <div className="track-grid">{tracks.map((track, index) => <article className="track" key={track.id}><span>0{index + 1}</span><div><h3>{track.label}</h3><p>{track.note}</p></div><b>{projects.filter(project => project.track === track.id).length}</b></article>)}</div>
      </section>

      <section className="catalog" id="projects">
        <div className="section-title"><div><p className="eyebrow">02 / SELECTED WORK</p><h2>Inspect the work behind the claim.</h2></div><p>Methods, examples and runnable checks.<br/>Every project states what its evidence can support.</p></div>
        <div className="controls"><div className="filters" role="group" aria-label="Filter by project category">{categories.map(([id, label]) => <button key={id} aria-pressed={category === id} onClick={() => setCategory(id)}>{label}</button>)}</div><label className="search">Search skills or projects<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Try Python or localization" /></label></div>
        <p className="count" aria-live="polite">{selected.length} projects shown</p>
        <div className="project-grid">{selected.map((project) => <article className="project" key={project.id}><p className="tag">{project.tag}</p><p className="track-label">{trackLabels[project.track]}</p><h3>{project.title}</h3>
          <p className="project-timeline"><strong>{project.timeline.heading}</strong><br />{project.timeline.detail}</p>
          <p>{project.summary}</p><p className="evidence">{project.evidence}</p><details><summary>Evidence & limitations</summary><p>{project.provenance}</p><p>{project.limitations}</p></details><a className="project-link" href={project.url}>Inspect repository <span aria-hidden="true">↗</span></a></article>)}</div>
        {!selected.length && <div className="empty"><h3>No matching projects</h3><p>Try a broader term or clear the filters.</p><button onClick={() => { setQuery(''); setCategory('all'); }}>Clear filters</button></div>}
      </section>

      <section className="review" id="review">
        <div className="section-title"><div><p className="eyebrow">03 / INTERACTIVE REVIEW LAB</p><h2>Which conclusion does the evidence support?</h2></div><p>A constructed teaching example.<br/>No external factual knowledge is required.</p></div>
        <div className="source-record"><b>SOURCE RECORD</b><p>100 items were reviewed. 84 were accepted; 16 required rework. No independent accuracy audit was conducted.</p></div>
        <div className="choices">{[
          ['A', 'All 100 reviewed items were accurate, demonstrating 100% quality.'],
          ['B', '84% of reviewed items were accepted; the remaining 16% required rework. Acceptance does not establish accuracy.'],
        ].map(([id, text]) => <button key={id} aria-pressed={choice === id} onClick={() => setChoice(id)}><span>CANDIDATE {id}</span>{text}</button>)}</div>
        <div className="decision" aria-live="polite">{decision ? <><b>{decision.accepted ? 'SUPPORTED CONCLUSION' : 'REVIEW THE CLAIM'}</b><p>{decision.reason}</p></> : <p>Select a candidate to inspect the reasoning.</p>}</div>
      </section>

      <section className="method" id="method"><div><p className="eyebrow">04 / HOW TO READ THIS PORTFOLIO</p><h2>Public in 2026.<br/>Methods built over time.</h2></div><div><p>This professional portfolio was consolidated and published in 2026 to make evaluation and engineering work inspectable. The public edition turns recurring methods from project-based work since 2023 into independent case studies that can be reviewed without exposing restricted materials.</p><p>Each repository documents its own data origin, method and limits. Public examples use synthetic, constructed or public data; they demonstrate transferable practice rather than client delivery or platform affiliation.</p><a href="https://github.com/mcgrannbiggieri-star">Explore supporting GitHub evidence ↗</a></div></section>
    </main>
    <footer><span>Jinkun Huang · AI evaluation & engineering</span><span>2026 public portfolio edition</span></footer>
  </>;
}
