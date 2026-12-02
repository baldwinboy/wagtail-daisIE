import assert from 'node:assert/strict';
import test from 'node:test';

function stubGlobal(name, value) {
  if (!(name in globalThis)) {
    Object.defineProperty(globalThis, name, {
      value,
      configurable: true,
      writable: true,
    });
  }
  return globalThis[name];
}

class FakeController {}

stubGlobal('window', {});
globalThis.window = globalThis;
globalThis.StimulusModule = { Controller: FakeController };
globalThis.wagtail = { app: { register() {} } };
globalThis.document = { createElement: () => ({}) };

await import(
  '../../src/wagtail_daisIE/static/wagtail_daisIE/js/block_controllers.js'
);

const { logicLabelFor, switchKeyOptionEntries } =
  globalThis.daisieBlockControllers;

function input(name, value) {
  return { name, value };
}

function form(inputs) {
  const keys = inputs.filter((item) => item.name.endsWith('-logic_key'));
  return {
    querySelectorAll(selector) {
      if (selector === 'input[name$="-logic_label"]') {
        return inputs.filter((item) => item.name.endsWith('-logic_label'));
      }
      return keys;
    },
  };
}

test('logicLabelFor finds the sibling label input', () => {
  const inputs = [
    input('body-0-value-logic_key', 'notify'),
    input('body-0-value-logic_label', 'Notify me'),
  ];
  assert.equal(
    logicLabelFor(form(inputs), inputs[0]),
    'Notify me',
  );
});

test('a labelled key uses the label', () => {
  const inputs = [
    input('body-0-value-logic_key', 'notify'),
    input('body-0-value-logic_label', 'Notify me'),
  ];
  assert.deepEqual(switchKeyOptionEntries(form(inputs), form(inputs).querySelectorAll("input[name$=\"-logic_key\"]")), [
    { value: 'notify', label: 'Notify me' },
  ]);
});

test('an unlabelled key falls back to the key', () => {
  const inputs = [
    input('body-0-value-logic_key', 'alerts'),
    input('body-0-value-logic_label', ''),
  ];
  assert.deepEqual(switchKeyOptionEntries(form(inputs), form(inputs).querySelectorAll("input[name$=\"-logic_key\"]")), [
    { value: 'alerts', label: 'alerts' },
  ]);
});

test('keys without a label input fall back to the key', () => {
  const inputs = [input('body-0-value-logic_key', 'notify')];
  assert.deepEqual(switchKeyOptionEntries(form(inputs), form(inputs).querySelectorAll("input[name$=\"-logic_key\"]")), [
    { value: 'notify', label: 'notify' },
  ]);
});

test('blank keys are skipped', () => {
  const inputs = [input('body-0-value-logic_key', '  ')];
  assert.deepEqual(switchKeyOptionEntries(form(inputs), form(inputs).querySelectorAll("input[name$=\"-logic_key\"]")), []);
});

test('duplicate keys keep one entry per controller with its own label', () => {
  const inputs = [
    input('body-0-value-logic_key', 'notify'),
    input('body-0-value-logic_label', 'Notify me'),
    input('body-1-value-logic_key', 'notify'),
    input('body-1-value-logic_label', 'Second notify'),
  ];
  assert.deepEqual(switchKeyOptionEntries(form(inputs), form(inputs).querySelectorAll("input[name$=\"-logic_key\"]")), [
    { value: 'notify', label: 'Notify me' },
    { value: 'notify', label: 'Second notify' },
  ]);
});
