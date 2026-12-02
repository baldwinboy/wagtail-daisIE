import assert from 'node:assert/strict';
import test from 'node:test';

globalThis.window = globalThis;

function fakeElement(tagName) {
  return {
    tagName,
    value: '',
    textContent: '',
    children: [],
    appendChild(child) {
      this.children.push(child);
      return child;
    },
  };
}

globalThis.document = { createElement: fakeElement };

await import(
  '../../src/wagtail_daisIE/static/wagtail_daisIE/js/model_field_select.js'
);

const { ModelFieldSelectController } = globalThis.daisieModelFieldSelect;

function makeSelect(value = '', emptyLabel = 'Use the field name') {
  const select = fakeElement('SELECT');
  select.value = value;
  select.getAttribute = (name) =>
    name === 'data-daisie-model-field-empty-label' ? emptyLabel : null;
  return select;
}

function makeController(modelValue, select) {
  const controller = new ModelFieldSelectController();
  controller.element = select;
  controller.modelSelect = { value: modelValue };
  return controller;
}

globalThis.WAGTAIL_DAISIE_CONTEXT_MODELS = {
  member: {
    formFields: [
      { name: 'username', label: 'Username' },
      { name: 'email', label: 'Email' },
    ],
  },
  empty: { formFields: [] },
};

test('sync repopulates options from the runtime state', () => {
  const select = makeSelect();
  const controller = makeController('member', select);
  controller.sync();
  const values = select.children.map((option) => option.value);
  assert.deepEqual(values, ['', 'username', 'email']);
  assert.equal(select.children[0].textContent, 'Use the field name');
  assert.equal(select.children[1].textContent, 'Username');
});

test('a valid current value is preserved', () => {
  const select = makeSelect('email');
  const controller = makeController('member', select);
  controller.sync();
  const values = select.children.map((option) => option.value);
  assert.deepEqual(values, ['', 'username', 'email']);
  assert.equal(select.value, 'email');
});

test('a value missing from the new model resets to blank', () => {
  const select = makeSelect('');
  const controller = makeController('empty', select);
  select.value = 'username';
  controller.sync();
  assert.equal(select.children.length, 1);
  assert.equal(select.children[0].value, '');
});

test('no runtime state keeps only the blank option', () => {
  const select = makeSelect('');
  const controller = makeController('unknown', select);
  controller.sync();
  assert.deepEqual(
    select.children.map((option) => option.value),
    [''],
  );
});

test('connect does nothing without an instance_model select', () => {
  const controller = new ModelFieldSelectController();
  controller.element = { closest: () => null };
  controller.connect();
  assert.equal(controller.modelSelect, undefined);
});
