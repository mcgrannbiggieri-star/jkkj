import test from 'node:test';
import assert from 'node:assert/strict';
import { projects, tracks, filterProjects, evaluateChoice } from '../lib/catalog.mjs';

test('catalog has unique IDs and inspectable evidence links', () => {
  assert.equal(new Set(projects.map(p => p.id)).size, projects.length);
  assert.equal(projects.length, 6);
  for (const p of projects) {
    assert.equal(new URL(p.url).hostname, 'github.com');
    assert.ok(p.limitations.length > 40);
    assert.ok(p.provenance.length > 40);
  }
});
test('six core projects are organized into four recruiter-facing tracks', () => {
  assert.deepEqual(tracks.map(track => track.id), ['response', 'code-model', 'language-search', 'annotation']);
  assert.deepEqual(
    Object.fromEntries(tracks.map(track => [track.id, projects.filter(project => project.track === track.id).map(project => project.id)])),
    {
      response: ['bilingual'],
      'code-model': ['regression', 'code'],
      'language-search': ['search', 'localization'],
      annotation: ['coco'],
    },
  );
});
test('filters support skill matching, combined text and empty results', () => {
  assert.deepEqual(filterProjects(projects, 'all', 'COCO').map(p => p.id), ['coco']);
  assert.equal(filterProjects(projects, 'language', '').length, 3);
  assert.equal(filterProjects(projects, 'engineering', 'nonsense-query').length, 0);
  assert.equal(filterProjects(projects, 'all', '  PYTHON  ').length, 3);
});
test('evaluation returns evidence-based feedback for both choices', () => {
  assert.equal(evaluateChoice('B').accepted, true);
  assert.equal(evaluateChoice('A').accepted, false);
  assert.match(evaluateChoice('A').reason, /84/);
  assert.match(evaluateChoice('B').reason, /16/);
  assert.throws(() => evaluateChoice('C'), /Unknown/);
});
