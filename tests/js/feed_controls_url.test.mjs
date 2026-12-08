import assert from 'node:assert/strict';
import test from 'node:test';

globalThis.window = globalThis;
globalThis.document = {
  readyState: 'complete',
  addEventListener() {},
  querySelectorAll() {
    return [];
  },
};
globalThis.addEventListener = function () {};

await import(
  '../../src/wagtail_daisIE/static/wagtail_daisIE/js/feed_controls.js'
);

const { buildQuery } = globalThis.daisieFeedControls;

test('filter changes drop legacy limit and offset', () => {
  const query = buildQuery(
    '?limit=3&offset=20&page=2&filter_active=1&layout=list&block=x&fragment=y',
    [
      ['filter_active', '0'],
      ['feed_search', 'ada'],
      ['empty', ''],
    ],
    '',
  );
  const params = new URLSearchParams(query);
  assert.equal(params.get('limit'), null);
  assert.equal(params.get('offset'), null);
  assert.equal(params.get('page'), null);
  assert.equal(params.get('block'), null);
  assert.equal(params.get('fragment'), null);
  assert.equal(params.get('layout'), null);
  assert.deepEqual(params.getAll('filter_active'), ['0']);
  assert.equal(params.get('feed_search'), 'ada');
  assert.equal(params.get('empty'), null);
});

test('load more sets the page and keeps filters', () => {
  const query = buildQuery(
    '?filter_active=1&limit=3',
    [['filter_active', '1']],
    '2',
  );
  const params = new URLSearchParams(query);
  assert.equal(params.get('page'), '2');
  assert.deepEqual(params.getAll('filter_active'), ['1']);
  assert.equal(params.get('limit'), null);
});
