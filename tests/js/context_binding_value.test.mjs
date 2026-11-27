import assert from 'node:assert/strict';
import test from 'node:test';

globalThis.window = globalThis;

function baseWidgetDefinition() {
  return {
    prototype: {
      render() {
        return this;
      },
    },
  };
}

globalThis.WAGTAIL_DAISIE = { WidgetDefinition: baseWidgetDefinition() };
globalThis.telepath = { register() {} };
globalThis.StimulusModule = { Controller: class {} };

const registered = {};
globalThis.wagtail = {
  app: {
    register(name, controller) {
      registered[name] = controller;
    },
  },
};

await import(
  '../../src/wagtail_daisIE/static/wagtail_daisIE/js/context_binding_value.js'
);

class FakeElement {
  constructor() {
    this.hidden = { value: '42' };
    this.display = { innerHTML: '<a href="/x">Saved</a>' };
  }

  querySelector(selector) {
    if (selector === '[data-context-binding-value]') {
      return this.hidden;
    }
    if (selector === '[data-daisie-binding-display]') {
      return this.display;
    }
    return null;
  }
}

test('keyChanged clears the hidden value and display', () => {
  const Controller = registered['daisie-context-binding'];
  assert.ok(Controller, 'controller registered');
  const controller = new Controller();
  controller.element = new FakeElement();
  controller.connect();
  controller.keyChanged({ target: { closest: () => ({}) } });
  assert.equal(controller.element.hidden.value, '');
  assert.equal(controller.element.display.innerHTML, '');
});

test('keyChanged ignores other fields', () => {
  const Controller = registered['daisie-context-binding'];
  const controller = new Controller();
  controller.element = new FakeElement();
  controller.connect();
  controller.keyChanged({ target: { closest: () => null } });
  assert.equal(controller.element.hidden.value, '42');
});
