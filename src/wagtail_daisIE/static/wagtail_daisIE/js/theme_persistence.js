/**
 * Persist the visitor's DaisyUI theme choice.
 *
 * The menu theme toggle is a ``.theme-controller`` input whose value names the
 * alternate theme. This script stores the choice in a cookie (so the server can
 * render the right ``data-theme`` on AllAuth and other non-page chrome) and in
 * localStorage, then re-applies it on load.
 */
(function (root) {
  'use strict';

  var COOKIE = 'daisie_theme';
  var STORAGE = 'daisie-theme';

  function readCookie(cookieString) {
    var source =
      cookieString == null
        ? root && root.document
          ? root.document.cookie
          : ''
        : cookieString;
    var match = (source || '').match(
      new RegExp('(?:^|;\\s*)' + COOKIE + '=([^;]*)'),
    );
    return match ? decodeURIComponent(match[1]) : '';
  }

  function writeCookie(value, document) {
    var doc = document || (root ? root.document : null);
    if (!doc) return '';
    var maxAge = 60 * 60 * 24 * 365;
    var cookie =
      COOKIE +
      '=' +
      encodeURIComponent(value) +
      '; path=/; max-age=' +
      maxAge +
      '; samesite=lax';
    doc.cookie = cookie;
    return cookie;
  }

  function safeStorage(storage) {
    if (storage) return storage;
    try {
      return root ? root.localStorage : null;
    } catch (_e) {
      return null;
    }
  }

  function storedTheme(storage, cookieString) {
    var store = safeStorage(storage);
    var value = '';
    try {
      value = (store && store.getItem(STORAGE)) || '';
    } catch (_e) {
      value = '';
    }
    if (value) {
      writeCookie(value);
      return value;
    }
    return readCookie(
      cookieString != null
        ? cookieString
        : root && root.document
          ? root.document.cookie
          : '',
    );
  }

  function controllers(document) {
    var doc = document || (root ? root.document : null);
    if (!doc) return [];
    return Array.prototype.slice.call(
      doc.querySelectorAll('input.theme-controller'),
    );
  }

  function apply(theme, document) {
    var doc = document || (root ? root.document : null);
    if (!theme || !doc) return;
    doc.documentElement.setAttribute('data-theme', theme);
    controllers(doc).forEach(function (input) {
      input.checked = input.value === theme;
    });
  }

  function remember(theme, storage, document) {
    if (!theme) return;
    var store = safeStorage(storage);
    try {
      if (store) store.setItem(STORAGE, theme);
    } catch (_e) {
      /* storage unavailable; the cookie still works */
    }
    writeCookie(theme, document || (root ? root.document : null));
  }

  function defaultTheme(document) {
    var doc = document || (root ? root.document : null);
    if (!doc) return 'bakery';
    return doc.documentElement.getAttribute('data-theme') || 'bakery';
  }

  function init(document, storage) {
    var doc = document || (root ? root.document : null);
    var store = safeStorage(storage);
    var theme = storedTheme(store, doc ? doc.cookie : '');
    try {
      var persisted = store ? store.getItem(STORAGE) : '';
      if (persisted) writeCookie(persisted, doc);
    } catch (_e) {
      /* ignore */
    }
    if (theme) {
      apply(theme, doc);
    } else {
      apply(defaultTheme(doc), doc);
    }
    var fallback = defaultTheme(doc);
    controllers(doc).forEach(function (input) {
      input.addEventListener('change', function () {
        if (input.checked) {
          apply(input.value, doc);
          remember(input.value, store, doc);
        } else {
          apply(fallback, doc);
          remember(fallback, store, doc);
        }
      });
    });
  }

  var api = {
    COOKIE: COOKIE,
    STORAGE: STORAGE,
    readCookie: readCookie,
    writeCookie: writeCookie,
    storedTheme: storedTheme,
    apply: apply,
    remember: remember,
    defaultTheme: defaultTheme,
    init: init,
  };

  if (root) {
    root.daisieThemePersistence = api;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }

  function run() {
    init();
  }

  if (root && root.document) {
    if (root.document.readyState === 'loading') {
      root.document.addEventListener('DOMContentLoaded', run);
    } else {
      run();
    }
  }
})(
  typeof window !== 'undefined'
    ? window
    : typeof globalThis !== 'undefined'
      ? globalThis
      : {},
);
