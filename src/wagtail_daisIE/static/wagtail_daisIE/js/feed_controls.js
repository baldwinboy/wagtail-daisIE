(function () {
  'use strict';

  if (window.__daisieFeedControlsLoaded) {
    return;
  }
  window.__daisieFeedControlsLoaded = true;

  function selectedClasses(element) {
    return (element.getAttribute('data-daisie-selected-class') || 'btn-active')
      .trim()
      .split(/\s+/)
      .filter(Boolean);
  }

  function targetFor(input) {
    return input.closest('[data-daisie-selected-class]') || input;
  }

  function sync(input) {
    var target = targetFor(input);
    selectedClasses(target).forEach(function (name) {
      target.classList.toggle(name, input.checked);
    });
  }

  function syncGroup(input) {
    var form = input.form || input.closest('form');
    if (input.type === 'radio' && input.name && form) {
      form.querySelectorAll('input[type="radio"]').forEach(function (radio) {
        if (radio.name === input.name) {
          sync(radio);
        }
      });
      return;
    }
    sync(input);
  }

  function syncAll(root) {
    (root || document)
      .querySelectorAll('[data-daisie-selectable]')
      .forEach(sync);
  }

  document.addEventListener('change', function (event) {
    var input = event.target.closest('[data-daisie-selectable]');
    if (input) {
      syncGroup(input);
    }
  });

  function buildQuery(search, entries, requestedPage) {
    var params = new URLSearchParams(search);
    Array.from(params.keys()).forEach(function (key) {
      if (
        key.indexOf('filter_') === 0 ||
        key === 'feed_search' ||
        key === 'layout'
      ) {
        params.delete(key);
      }
    });

    ['block', 'layout_token', 'page', 'fragment', 'limit', 'offset'].forEach(
      function (key) {
        params.delete(key);
      },
    );

    entries.forEach(function (entry) {
      var key = entry[0];
      var value = entry[1];
      if (
        key === 'block' ||
        key === 'layout_token' ||
        key === 'page' ||
        key === 'limit' ||
        key === 'offset' ||
        value === ''
      ) {
        return;
      }
      params.append(key, value);
    });

    if (requestedPage) {
      params.set('page', requestedPage);
    }
    return params.toString();
  }

  function updateUrl(form, requestedPage) {
    if (
      !window.history ||
      !window.history.replaceState ||
      !window.URLSearchParams ||
      !window.FormData
    ) {
      return;
    }

    var entries = [];
    new FormData(form).forEach(function (value, key) {
      entries.push([key, value]);
    });
    var query = buildQuery(window.location.search, entries, requestedPage);
    try {
      window.history.replaceState(
        null,
        '',
        window.location.pathname + (query ? '?' + query : ''),
      );
    } catch (_error) {
      /* URL updates are progressive enhancement only. */
    }
  }

  document.addEventListener('htmx:afterRequest', function (event) {
    if (!event.detail || event.detail.successful === false) {
      return;
    }
    var trigger = event.detail.elt;
    if (!trigger || !trigger.closest) {
      return;
    }
    if (!trigger.matches('[data-daisie-feed-form], [data-daisie-feed-more]')) {
      return;
    }
    var root = trigger.closest('[data-daisie-feed]');
    if (!root) {
      return;
    }
    var forms = root.querySelectorAll('[data-daisie-feed-form]');
    if (forms.length === 1) {
      var requestedPage = '';
      if (trigger.matches('[data-daisie-feed-more]')) {
        requestedPage = trigger.getAttribute('data-daisie-feed-page') || '';
      }
      updateUrl(forms[0], requestedPage);
    }
  });

  function ready() {
    syncAll(document);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ready);
  } else {
    ready();
  }
  window.addEventListener('pageshow', ready);

  window.daisieFeedControls = { buildQuery: buildQuery };
})();
