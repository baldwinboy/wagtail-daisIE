import assert from 'node:assert/strict';
import test from 'node:test';

import '../../src/wagtail_daisIE/static/wagtail_daisIE/js/theme_persistence.js';

const { readCookie, writeCookie, storedTheme, apply, remember, defaultTheme } =
  globalThis.daisieThemePersistence;

test('readCookie returns empty when absent', () => {
  assert.equal(readCookie(''), '');
  assert.equal(readCookie('foo=bar'), '');
});

test('readCookie returns the stored theme', () => {
  assert.equal(readCookie('daisie_theme=dark; path=/'), 'dark');
  assert.equal(readCookie('other=x; daisie_theme=bakery'), 'bakery');
});

test('writeCookie returns a cookie string', () => {
  const doc = { cookie: '' };
  const result = writeCookie('dark', doc);
  assert.match(result, /^daisie_theme=dark;/);
  assert.match(doc.cookie, /daisie_theme=dark/);
});

test('storedTheme prefers localStorage over cookie', () => {
  const storage = { getItem: () => 'dark' };
  const value = storedTheme(storage, 'daisie_theme=light');
  assert.equal(value, 'dark');
});

test('storedTheme falls back to cookie', () => {
  const storage = { getItem: () => null };
  const value = storedTheme(storage, 'daisie_theme=bakery');
  assert.equal(value, 'bakery');
});

test('apply sets data-theme and toggle state', () => {
  const input = { value: 'dark', checked: false };
  const doc = {
    documentElement: { setAttribute(name, value) { this[name] = value; } },
    querySelectorAll() {
      return [input];
    },
  };
  apply('dark', doc);
  assert.equal(doc.documentElement['data-theme'], 'dark');
  assert.equal(input.checked, true);
});

test('remember writes storage and cookie', () => {
  const storage = { setItem: (k, v) => { storage[k] = v; } };
  const doc = { cookie: '' };
  remember('dark', storage, doc);
  assert.equal(storage['daisie-theme'], 'dark');
  assert.match(doc.cookie, /daisie_theme=dark/);
});

test('defaultTheme falls back to bakery', () => {
  const doc = { documentElement: { getAttribute: () => null } };
  assert.equal(defaultTheme(doc), 'bakery');
});
