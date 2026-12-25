# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [5.0.2](https://github.com/baldwinboy/wagtail-daisIE/compare/v5.0.1...v5.0.2) (2026-12-25)


### Bug Fixes

* amend authentication field ([246c19c](https://github.com/baldwinboy/wagtail-daisIE/commit/246c19c3a5bc608eebe8050a1f1171233babd438))

## [5.0.1](https://github.com/baldwinboy/wagtail-daisIE/compare/v5.0.0...v5.0.1) (2026-12-16)


### Bug Fixes

* amend allauth ui ([b42cfc9](https://github.com/baldwinboy/wagtail-daisIE/commit/b42cfc9891e6e756d70ddf30384c453be2484f7b))

## [5.0.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v4.0.0...v5.0.0) (2026-12-08)


### Miscellaneous Chores

* release 5.0.0 ([72200e7](https://github.com/baldwinboy/wagtail-daisIE/commit/72200e71e166aa52d0623194bb5121e5679ba20e))

## [4.0.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.7.2...v4.0.0) (2026-12-02)


### ⚠ BREAKING CHANGES

* **tailwind:** server-side compile_css_for_html
* **notifications:** campaign recipient modes and CMS send
* **dc:** several undocumented public helpers are removed:
    - blocks/forms.py (BlockFormField, ThemedFormMixin, ThemedModelFormMixin)
    - DaisyUIThemeColorPanel, IconField, IconValue.is_wagtail,
      DEFAULT_ICONIFY_COLLECTIONS, Recipient.as_dict,
      AccountURLs.reset_password_from_key_url/confirm_email_url
    - compile_classnames, resolved_palette_keys, get_detail_page_keys,
      bridges_for_template, get_allauth_email, reset_providers
    - FILTER_TYPES, resolve_choices, apply_filters
    - EmailCopyrightBlock, EmailBlockquoteBlock and emails/blocks/blockquote.html
    - the get_detail_pages/get_form_field_types/get_allauth_emails use_cache
      keyword and render_feed's page_number argument
* daisyui_styles, the committed daisy.css/daisie-responsive.css files, and WAGTAIL_DAISIE_RESPONSIVE_CSS are removed. Templates must use daisyui_jit_placeholder with TailwindCSSMiddleware.

### Features

* **actions:** add action form container design ([b7aa1f1](https://github.com/baldwinboy/wagtail-daisIE/commit/b7aa1f1c4551b9ed21e4ee939e1d12dac28ebb18))
* **actions:** add optional action field presets ([8535a34](https://github.com/baldwinboy/wagtail-daisIE/commit/8535a34f9faf60fffd38d2f84f879295f8d470a3))
* **actions:** make confirmations optional streams ([d91a383](https://github.com/baldwinboy/wagtail-daisIE/commit/d91a3838248de5ad507af4cca5c14d191c47848e))
* **actions:** render and design confirmation dialogs ([61302ca](https://github.com/baldwinboy/wagtail-daisIE/commit/61302ca23f6208c4b48a6eb200f82826a0e84e2e))
* **actions:** render configured action form presets ([19b9d0a](https://github.com/baldwinboy/wagtail-daisIE/commit/19b9d0a5ea09c984a7428af966981da6a8caf7da))
* **actions:** validate action form editor overrides ([08752df](https://github.com/baldwinboy/wagtail-daisIE/commit/08752df9dbacbf9e1c286c133556b7bdce1a053d))
* add JIT compiler ([e07cc9d](https://github.com/baldwinboy/wagtail-daisIE/commit/e07cc9d7f14b5a2b96e12b7d598d5225196b92f2))
* add justify-center to the alignment chooser ([9966d17](https://github.com/baldwinboy/wagtail-daisIE/commit/9966d17fdcca8b91be118a25cdfb24b667399d48))
* **audience:** redirect denied pages to any link destination ([2f2cfd6](https://github.com/baldwinboy/wagtail-daisIE/commit/2f2cfd68e6a505edf04dce1760002884b2576719))
* close AG acceptance gaps ([3310c41](https://github.com/baldwinboy/wagtail-daisIE/commit/3310c4166cffd8dfb0a765a01ee31fbac15fbe41))
* compile Tailwind CSS at request time ([4d3407c](https://github.com/baldwinboy/wagtail-daisIE/commit/4d3407c712fee2c72da9e1a31da3ea633f798c7c))
* **demo:** unify default theme and theme toggle persistence (DP-11) ([e9fee91](https://github.com/baldwinboy/wagtail-daisIE/commit/e9fee91cbe839d1d1f8396ec8f099ea727ae7b45))
* **feeds:** add a friendly title with internal-name slug sync ([497c575](https://github.com/baldwinboy/wagtail-daisIE/commit/497c57539aec422f827240f13bb7a0fbe02d092f))
* **forms:** add field layout to form pages and action forms ([7dd03ad](https://github.com/baldwinboy/wagtail-daisIE/commit/7dd03ad7bec7068b2ab6a91a066a74ffcd0b71f0))
* **forms:** add shared field layout primitives ([5dd0765](https://github.com/baldwinboy/wagtail-daisIE/commit/5dd0765bb926b63d3cf01afeb866345da118aa4e))
* improve action confirmation dialog control ([68a07a7](https://github.com/baldwinboy/wagtail-daisIE/commit/68a07a75f0d0571ffc5c5beb01ad4320d59d0ced))
* improve action form field control ([623a092](https://github.com/baldwinboy/wagtail-daisIE/commit/623a092a5b351dabb3734a4e13321e9aea9ffc8d))
* **inputs:** add checkbox and toggle helper placement ([fc4b33a](https://github.com/baldwinboy/wagtail-daisIE/commit/fc4b33a7225f5d8bfb271102845f85f7ee9f1be2))
* **inputs:** add field layout to checkbox and toggle ([66fcaee](https://github.com/baldwinboy/wagtail-daisIE/commit/66fcaee8f50ce90587f80152192dc56a9d7e1630))
* **inputs:** complete field layout controls for input blocks ([e2d3182](https://github.com/baldwinboy/wagtail-daisIE/commit/e2d318215b5078d2997b6c581b9c4b92f2ffa578))
* **links:** restore icon-only accessible controls ([6dcb52c](https://github.com/baldwinboy/wagtail-daisIE/commit/6dcb52c89b7727d8a1e43bbfe09a6bb148f21f2f))
* **menus:** isolate menus from page design ([34f39c5](https://github.com/baldwinboy/wagtail-daisIE/commit/34f39c5ef516b84e4b69332c32be58409dc12778))
* **menus:** render branding in every layout ([3037622](https://github.com/baldwinboy/wagtail-daisIE/commit/3037622d11ffa5618fbb4436d45f6b1506b5afea))
* **menus:** render link list design in megamenu ([127389c](https://github.com/baldwinboy/wagtail-daisIE/commit/127389caef0a8188b18242f5c352d031b2c4fbdd))
* **notifications:** campaign recipient modes and CMS send ([c742ae0](https://github.com/baldwinboy/wagtail-daisIE/commit/c742ae0e14e0a3ae9391f8b3a1dbd99b92c32d8e))
* **notifications:** multi-audience campaigns and internal unsubscribe (CR-1, CR-2) ([e9fee91](https://github.com/baldwinboy/wagtail-daisIE/commit/e9fee91cbe839d1d1f8396ec8f099ea727ae7b45))
* seed bakery demo ([f18d1f8](https://github.com/baldwinboy/wagtail-daisIE/commit/f18d1f882975a36e967cf0f3cda63f71c88f36e5))
* **tabs:** add tab-safe layout palettes and nesting guard ([efcece0](https://github.com/baldwinboy/wagtail-daisIE/commit/efcece0030aee3a786db385a9f53f678b160f588))
* **tailwind:** server-side compile_css_for_html ([3aef339](https://github.com/baldwinboy/wagtail-daisIE/commit/3aef33914c97bcd9597b1a49e42d26c2bd029235))
* **visibility:** audit and align toggle and swap controls ([2a785f0](https://github.com/baldwinboy/wagtail-daisIE/commit/2a785f0252998a7fc18a2e74b451aefcbac20bf7))


### Bug Fixes

* **actions:** render post-submit alerts consistently ([9189d9a](https://github.com/baldwinboy/wagtail-daisIE/commit/9189d9ae872896d196d648a68a08ce131071162e))
* **actions:** stop action form inheriting container design ([8619c60](https://github.com/baldwinboy/wagtail-daisIE/commit/8619c601b8943b7ef4597e54c0668de16502bcb9))
* correctness hardening for feeds, actions and binding search ([b183d56](https://github.com/baldwinboy/wagtail-daisIE/commit/b183d562ad8a16051cea0fde1b1a6e418d4f06f1))
* **design:** stop parent design cascading ([ed30cbe](https://github.com/baldwinboy/wagtail-daisIE/commit/ed30cbe023cecb35f163dbafe8d1f9b172fbd6e5))
* fail loudly on form instance errors and add audience denial hook ([874b936](https://github.com/baldwinboy/wagtail-daisIE/commit/874b936c5c5dc54cd3df7d73ea01df5ceb489c1f))
* honour media aspect design and seed full-width video embeds ([b8dcb51](https://github.com/baldwinboy/wagtail-daisIE/commit/b8dcb5176ec431290b662a3751b2acfc6b9c6dbe))


### Performance Improvements

* **blocks:** store sparse struct values ([029591e](https://github.com/baldwinboy/wagtail-daisIE/commit/029591ed6e1e919efc59be730785e0e36f30b471))
* **context:** centralize querysets and split cached metadata ([c80640e](https://github.com/baldwinboy/wagtail-daisIE/commit/c80640ea8b3b3b8de2f0e1dcbb14ab8e6410f382))
* **context:** render saved bindings without background requests ([013971e](https://github.com/baldwinboy/wagtail-daisIE/commit/013971e8f3200dd196673e65007bcebfc9334d03))
* **feeds:** bound filter choices and resolve them once ([9cb2444](https://github.com/baldwinboy/wagtail-daisIE/commit/9cb2444bcd347b2eada1e801ea2a431da3788f9a))
* **feeds:** paginate with a countless page and append load more ([975f062](https://github.com/baldwinboy/wagtail-daisIE/commit/975f062da4e514a43ebd6f3c873e104cc6a0c508))
* **forms:** render one model-field selector per input ([b151ddf](https://github.com/baldwinboy/wagtail-daisIE/commit/b151ddf71fabfeb3f1e6e9db248dd1fa4b10c588))


### Documentation

* complete feed and package decision documentation ([2ac80cd](https://github.com/baldwinboy/wagtail-daisIE/commit/2ac80cd528f18ed59f5342130eec55918e2b729f))
* **help:** add action button, action form, field layout, toggle and switch guides ([4a2ce93](https://github.com/baldwinboy/wagtail-daisIE/commit/4a2ce935a242108aba4bf8e9b6fd93f0b86630bd))
* reconcile guides, block reference links and docs claims ([a04974a](https://github.com/baldwinboy/wagtail-daisIE/commit/a04974a3da3e3bb2c4078f034575fe3f1376b5e0))
* **roadmap:** add admin UI and feed performance stories ([79a63bf](https://github.com/baldwinboy/wagtail-daisIE/commit/79a63bfcbc3942a1c0dbd1359c731a8f8d4723ea))
* **roadmap:** add bakery demo parity epic ([d969c59](https://github.com/baldwinboy/wagtail-daisIE/commit/d969c5988748b8376188686a792d86bf8c2f3830))
* **roadmap:** add campaign recipient and unsubscribe stories ([624136a](https://github.com/baldwinboy/wagtail-daisIE/commit/624136aa14c789d932c0f27d21f99cbd566bfee4))
* **roadmap:** add correctness/refactor/dead-code/test/roadmap epics 15-20 ([e9fee91](https://github.com/baldwinboy/wagtail-daisIE/commit/e9fee91cbe839d1d1f8396ec8f099ea727ae7b45))
* **roadmap:** add the V-1 final summary ([8d3e572](https://github.com/baldwinboy/wagtail-daisIE/commit/8d3e572eecfba44d29b8ac043c49af2ff3e8003d))
* **roadmap:** check the demo migration criterion for V-1 ([b8c100d](https://github.com/baldwinboy/wagtail-daisIE/commit/b8c100d4ab5b36cc54220bd076374e512303e7cc))
* **roadmap:** close RM-3 and V-1 ([5971715](https://github.com/baldwinboy/wagtail-daisIE/commit/5971715c96df46022f7dad14237debd248cbb4fb))
* **roadmap:** mark AF-4 done ([95c60c8](https://github.com/baldwinboy/wagtail-daisIE/commit/95c60c888f98f2fe5c2d4abd49d9c13b222f9a5e))
* **roadmap:** mark FD-2 through FD-4 done ([b25a5c9](https://github.com/baldwinboy/wagtail-daisIE/commit/b25a5c95d4c66e1e05b501ff468d4472ac5e727e))
* **roadmap:** mark the DC cleanup epic done ([2df7785](https://github.com/baldwinboy/wagtail-daisIE/commit/2df77850276f4ed8ceb081da8dc3f3f82bdaa1b9))
* **roadmap:** reconcile statuses, defer demo parity, refresh V-1 ([d51da70](https://github.com/baldwinboy/wagtail-daisIE/commit/d51da70fc7fb8df50834db5f8bfe93b227516324))
* **roadmap:** record V-1 evidence and TH-2..TH-4 outcomes ([a24a31e](https://github.com/baldwinboy/wagtail-daisIE/commit/a24a31eff8769ed8ea601b08c1373df36452cb57))


### Code Refactoring

* **dc:** remove dead code and unreachable helpers ([1bd7f4a](https://github.com/baldwinboy/wagtail-daisIE/commit/1bd7f4a124c85a675d897ab4c43024b2030a52bd))

## [Unreleased]

### Bug Fixes

* memoise block `check()` so shared palette instances are validated once; the
  unmemoised walk visited millions of nodes and effectively hung
  `manage.py check`, `makemigrations` and `migrate`.

## [3.7.2](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.7.1...v3.7.2) (2026-11-09)


### Bug Fixes

* amend feeds ([6141da7](https://github.com/baldwinboy/wagtail-daisIE/commit/6141da761a570d9ad52501072655984d759c4ba6))

## [3.7.1](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.7.0...v3.7.1) (2026-11-04)


### Bug Fixes

* stop Tailwind scanning documentation for classes ([9f3b5ad](https://github.com/baldwinboy/wagtail-daisIE/commit/9f3b5ad821e4d900b2bcc85cd10c5ac3922c9f78))

## [3.7.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.6.2...v3.7.0) (2026-10-30)


### Features

* add responsive design ([b3cc314](https://github.com/baldwinboy/wagtail-daisIE/commit/b3cc3148811651db9ecc61db6376a8bae8dd7590))
* admin-controlled block visibility design ([0108f96](https://github.com/baldwinboy/wagtail-daisIE/commit/0108f9614e9856f034da94d6f884fa23775e93e7))
* expand container palettes ([fbc4836](https://github.com/baldwinboy/wagtail-daisIE/commit/fbc48363fd4d751a9e43f9e3645f61c8dd929276))
* per-child layout item controls ([3e2395a](https://github.com/baldwinboy/wagtail-daisIE/commit/3e2395aa4ac02c8ae3d994b087cb61a0c7a00041))


### Bug Fixes

* add missing classes ([c14f953](https://github.com/baldwinboy/wagtail-daisIE/commit/c14f953a748ed468523a000a792c5987e51e411a))
* amend css lint ([3f5e550](https://github.com/baldwinboy/wagtail-daisIE/commit/3f5e5501525d55f95c63040d88733fecb3018f21))
* ignore daisy sheets ([2fc186c](https://github.com/baldwinboy/wagtail-daisIE/commit/2fc186c49508ebda4cbe2e4a3f5cb76156b753ba))
* menu design ([5715784](https://github.com/baldwinboy/wagtail-daisIE/commit/5715784bbb8b55e519bba36afad642e169ecac02))
* migrate sliders ([cfd3d60](https://github.com/baldwinboy/wagtail-daisIE/commit/cfd3d60ba4613cf44cbe0f18df160e7d27413aba))
* remove hard-coded total ([4a4a603](https://github.com/baldwinboy/wagtail-daisIE/commit/4a4a603fab36041c5ebd5a0e2c03c941a89b9ee2))


### Documentation

* add agent operating contract to AGENTS.md ([d7833cd](https://github.com/baldwinboy/wagtail-daisIE/commit/d7833cd6ea9314602becb78a6b801bef211ff4f6))

## [3.6.2](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.6.1...v3.6.2) (2026-10-26)


### Bug Fixes

* form errors ([b18e583](https://github.com/baldwinboy/wagtail-daisIE/commit/b18e583356f594c3579fde97980c23abedbec506))

## [3.6.1](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.6.0...v3.6.1) (2026-10-26)


### Bug Fixes

* scrolling ([eb94f99](https://github.com/baldwinboy/wagtail-daisIE/commit/eb94f99517137a76c05dd0559ecb21ab6902907d))

## [3.6.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.5.1...v3.6.0) (2026-10-24)


### Features

* migrate color picker to stimulus ([cc937c0](https://github.com/baldwinboy/wagtail-daisIE/commit/cc937c06115f407718590a2f8e2100dcd82cc786))


### Bug Fixes

* layout ([0cac921](https://github.com/baldwinboy/wagtail-daisIE/commit/0cac921a3bac6800be72b0c775ec122375b10da4))
* migrate accordion item to details element ([2723839](https://github.com/baldwinboy/wagtail-daisIE/commit/2723839f2c3bcd8485a4f2aa157ff2f53ab03b54))
* normalise auto values ([ac5e921](https://github.com/baldwinboy/wagtail-daisIE/commit/ac5e9219a20e67fdd3d6a4a87a87211f5e201999))
* render marquee animation ([eb414b3](https://github.com/baldwinboy/wagtail-daisIE/commit/eb414b3325a2a06d909d9ca0dde8f781ff8a97f1))
* render prose ([fc956e6](https://github.com/baldwinboy/wagtail-daisIE/commit/fc956e61175e8994d99f669fdd6a2327f352eb7b))

## [3.5.1](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.5.0...v3.5.1) (2026-10-19)


### Miscellaneous Chores

* release 3.5.1 ([4a2bc2d](https://github.com/baldwinboy/wagtail-daisIE/commit/4a2bc2d36b0612fdcfa41d864cebf49d3b702c95))

## [3.5.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.5.0...v3.5.0) (2026-10-19)


### Features

* add account context value for allauth URLs ([348f1ab](https://github.com/baldwinboy/wagtail-daisIE/commit/348f1ab8c83d53c9961102b1fddd217a0c02fc28))
* add autocomplete ([bba562f](https://github.com/baldwinboy/wagtail-daisIE/commit/bba562f9ecf8e4969c522337e2be306978450343))
* add context bindings ([3f180cf](https://github.com/baldwinboy/wagtail-daisIE/commit/3f180cf287d886035e62f07770aa20dcc3bfa598))
* add draftail_text_utils plugin ([2cb3134](https://github.com/baldwinboy/wagtail-daisIE/commit/2cb31344e023e04992fc4d58630d566a85188ae7))
* add email logic and filters ([ae267eb](https://github.com/baldwinboy/wagtail-daisIE/commit/ae267eb8135961df9b833debda8336db2b31a036))
* add email templates ([d612491](https://github.com/baldwinboy/wagtail-daisIE/commit/d612491d8c40ae2a166ce192130fcb622613d1ab))
* add file upload ([f140cc6](https://github.com/baldwinboy/wagtail-daisIE/commit/f140cc698a2c18972ede0271315b6d64ee4b533f))
* add filters ([065e551](https://github.com/baldwinboy/wagtail-daisIE/commit/065e55168beaece7b608fad806fa1792a7b2a94f))
* add reusable blocks ([81a7b52](https://github.com/baldwinboy/wagtail-daisIE/commit/81a7b5298191ac69f989a04767538226d0784daf))
* add secure paths and detail pages ([1399cbb](https://github.com/baldwinboy/wagtail-daisIE/commit/1399cbbcfdec9370405b4d68b72df24e4de90db7))
* add settings layout ([1e59ea4](https://github.com/baldwinboy/wagtail-daisIE/commit/1e59ea457e8aa7b47111258e005c6c83e878a01f))
* add table block ([cc183ca](https://github.com/baldwinboy/wagtail-daisIE/commit/cc183caba88416c2309fc3b3cd38d881348f1e67))
* app-validated multi-attachment form fields ([f68257a](https://github.com/baldwinboy/wagtail-daisIE/commit/f68257a8feea054116fd7308ed70858740e19c4c))
* editor-designed attachment and autocomplete widgets ([05f3edd](https://github.com/baldwinboy/wagtail-daisIE/commit/05f3edd060fea5d779929c4137cceb05bf00de7f))
* enable form ordering ([80c872c](https://github.com/baldwinboy/wagtail-daisIE/commit/80c872c47b6825493a894d68a8564dc711c32d2d))
* honour designs in menus/cards/search, expose input blocks ([605f17a](https://github.com/baldwinboy/wagtail-daisIE/commit/605f17a01e4eb349d85f9509f41edb0c96a8d1fe))
* improve admin bound selections ([6e2ea01](https://github.com/baldwinboy/wagtail-daisIE/commit/6e2ea011c71238dbeeac4de4969c03ce36b57979))
* layout control and editor styling improvements ([feddf38](https://github.com/baldwinboy/wagtail-daisIE/commit/feddf38f11cf8a0d21fbd62a7b7f337fb2227ab8))
* migrate feed help to stimulus ([21786b2](https://github.com/baldwinboy/wagtail-daisIE/commit/21786b2c1de400cbb45ab6989e1e753387a99f02))
* migrate instance model chooser to stimulus ([c4d388c](https://github.com/baldwinboy/wagtail-daisIE/commit/c4d388c9aa2904af6a8382fc7f9f0281405b02df))
* migrate to htmx control ([b975985](https://github.com/baldwinboy/wagtail-daisIE/commit/b9759857294512e9b1093ebf4b56b92b81d80a35))
* reduce migration size ([1a52d5e](https://github.com/baldwinboy/wagtail-daisIE/commit/1a52d5e6c1e90dbc4e431c47db71dcebf9694a88))
* resolve context-bound dynamic styled links ([585d9c0](https://github.com/baldwinboy/wagtail-daisIE/commit/585d9c063247e193d0317b0f5ba7ded341a42315))
* trim tests ([4f0fdd8](https://github.com/baldwinboy/wagtail-daisIE/commit/4f0fdd8b4d7be92629f74a54bcad2b724d864909))


### Bug Fixes

* accept absolute paths in link and search URL blocks ([ef95ccf](https://github.com/baldwinboy/wagtail-daisIE/commit/ef95ccf0c45e1b775bfb74fe05597d7780224c19))
* add release please config ([1d9ae19](https://github.com/baldwinboy/wagtail-daisIE/commit/1d9ae1980c7bbaab967f81f81ac1f761a353edb3))
* add release please manifest ([5a1a162](https://github.com/baldwinboy/wagtail-daisIE/commit/5a1a162fcaa3c5da9202943f19c9a2b70d722084))
* add workflow call ([55ec604](https://github.com/baldwinboy/wagtail-daisIE/commit/55ec604d1ba5a6888fd8ab74f5c1cdc5e9523734))
* exclude migrations from linting ([4552da1](https://github.com/baldwinboy/wagtail-daisIE/commit/4552da1f9c101538faed07e052abb7636db1e62d))
* form field default ([a8543ce](https://github.com/baldwinboy/wagtail-daisIE/commit/a8543cedd81141b2cc86c58e8fbf2afcbca8ee33))
* make field picker reflect configured/dynamic form fields ([6d932d3](https://github.com/baldwinboy/wagtail-daisIE/commit/6d932d30f40e30a7537795d2d2cb58d969f8d7e4))
* migrate low-risk choosers to stimulus ([c7694e8](https://github.com/baldwinboy/wagtail-daisIE/commit/c7694e81653d0dcdc97f8bdb51520fc582a4de85))
* preload no theme if none available ([93749b8](https://github.com/baldwinboy/wagtail-daisIE/commit/93749b8e7a7b83be138530846ecee286d22fe2f0))
* remove incompatible python version tests ([8d57403](https://github.com/baldwinboy/wagtail-daisIE/commit/8d574039a31ec7e3540c6c52b91b71a49235113f))
* remove incompatible wagtail version tests ([6c70d3b](https://github.com/baldwinboy/wagtail-daisIE/commit/6c70d3bab19f9dc71c71858f2d41df4d26d8c472))
* remove template check ([012d7a0](https://github.com/baldwinboy/wagtail-daisIE/commit/012d7a0d2bae565b74ab513461d90741be7d9a0b))
* return usable labels from get_draftail_font_families ([c31f209](https://github.com/baldwinboy/wagtail-daisIE/commit/c31f20990321edf059add050185f50c2dd470ac7))


### Documentation

* wire up and document draftail in the demo ([16e4304](https://github.com/baldwinboy/wagtail-daisIE/commit/16e4304ef67313d8be3323d37442aab82b70e10c))


### Miscellaneous Chores

* release 3.5.0 ([a01eb2a](https://github.com/baldwinboy/wagtail-daisIE/commit/a01eb2aa5de85a458d69a520a6b84e696a5195c3))

## [3.4.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.3.0...v3.4.0) (2026-10-13)


### Features

* honour designs in menus/cards/search, expose input blocks ([605f17a](https://github.com/baldwinboy/wagtail-daisIE/commit/605f17a01e4eb349d85f9509f41edb0c96a8d1fe))
* layout control and editor styling improvements ([feddf38](https://github.com/baldwinboy/wagtail-daisIE/commit/feddf38f11cf8a0d21fbd62a7b7f337fb2227ab8))

## [Unreleased]

### Added

* Form fields now expose container, upload and choice-options design; form
  pages expose form design.
* Non-clickable menu items opt out of DaisyUI hover/cursor styling.
* Reusable `LayoutBlock` design primitive (row/column/wrapping row and column,
  1-6 column grid, wrap, justify, align, gap) and layout control on the
  autocomplete (`arrangement`, `options position`, `layout design`).
* `columns` (1-6 grid) on `TrayDesignBlock`; `wrap`/`gap` on `RowBlock`/
  `ColumnBlock`; configurable submit buttons on the newsletter signup blocks
  and the FAB trigger.
* Collapsed "Icon" and "Options" groups in block edit forms.
* Public imports for the autocomplete/file input blocks
  (`AutocompleteSelectMultipleBlock`, `FileInputBlock`, `INPUT_BLOCKS`,
  `AUTOCOMPLETE_BLOCKS`, ...) and docs for using them in a project's own
  `StreamField`; a configurable colour on the menu search box.
* `daisie_block_css` template tag for rendering a themed block's design classes
  where `{% include_block %}` cannot be used.

### Changed

* Upload-only form design moved from `input_design` to `upload_design`;
  existing values are not migrated automatically.
* The **Context binding** block and the **Layout override** feed block now use
  out-of-box Stimulus only: conditionals are driven by `w-rules` with
  prefix-correct keys from a server-rendered `Meta.form_template`, and the
  specific-instance combobox uses a single `w-swap` target (options ⇄ selected
  display with a clear action) plus `w-sync`. Pinning a specific instance now
  clears itself on save when the stored value does not belong to the selected
  model.

### Fixed

* Corrected invalid Wagtail admin `Meta.icon` names on 18 blocks.
* Autocomplete enhanced input now honours the editor's colour, size, error
  state, tray/item design and layout.
* `HeaderBlock` typography is no longer overridden by hardcoded heading classes;
  list headings render through the `HeaderBlock` template.
* Form pages apply the page background and page-level button design.
* Sidebar menu honours the `css_class` argument; tab panels are designable;
  feed layout toggles and action confirmation dialogs use the configured design;
  allauth OTP fields keep the input design.
* File input colour/size reached the image and attachment displays.
* Megamenu headings honour the `HeaderBlock` design; card shadow and marquee
  padding defaults survive a partial design; navbar search uses the menu item
  design.

### Removed

* Redundant top-level menu search fields; use the Search box menu item.
* Inert `collapsed` option on `IconChooserBlock.Meta` (FieldBlocks ignore it).
* The hand-rolled context-binding admin script and stylesheet
  (`context_binding_block.js`, `context_binding.css`), the
  `DynamicInstanceWidget`/`DynamicInstanceField`/`DynamicInstanceChooserBlock`
  and the JSON `dynamic_object_options` endpoint (replaced by the
  `binding_results` HTML fragment endpoint).

## [3.3.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.2.0...v3.3.0) (2026-10-13)


### Features

* app-validated multi-attachment form fields ([f68257a](https://github.com/baldwinboy/wagtail-daisIE/commit/f68257a8feea054116fd7308ed70858740e19c4c))
* editor-designed attachment and autocomplete widgets ([05f3edd](https://github.com/baldwinboy/wagtail-daisIE/commit/05f3edd060fea5d779929c4137cceb05bf00de7f))
* trim tests ([4f0fdd8](https://github.com/baldwinboy/wagtail-daisIE/commit/4f0fdd8b4d7be92629f74a54bcad2b724d864909))

## [3.2.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.1.1...v3.2.0) (2026-10-12)


### Features

* add reusable blocks ([81a7b52](https://github.com/baldwinboy/wagtail-daisIE/commit/81a7b5298191ac69f989a04767538226d0784daf))

## [3.1.1](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.1.0...v3.1.1) (2026-10-11)


### Bug Fixes

* make field picker reflect configured/dynamic form fields ([6d932d3](https://github.com/baldwinboy/wagtail-daisIE/commit/6d932d30f40e30a7537795d2d2cb58d969f8d7e4))

## [3.1.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v3.0.0...v3.1.0) (2026-10-09)


### Features

* add autocomplete ([bba562f](https://github.com/baldwinboy/wagtail-daisIE/commit/bba562f9ecf8e4969c522337e2be306978450343))
* migrate to htmx control ([b975985](https://github.com/baldwinboy/wagtail-daisIE/commit/b9759857294512e9b1093ebf4b56b92b81d80a35))


### Bug Fixes

* form field default ([a8543ce](https://github.com/baldwinboy/wagtail-daisIE/commit/a8543cedd81141b2cc86c58e8fbf2afcbca8ee33))
* migrate low-risk choosers to stimulus ([c7694e8](https://github.com/baldwinboy/wagtail-daisIE/commit/c7694e81653d0dcdc97f8bdb51520fc582a4de85))
* preload no theme if none available ([93749b8](https://github.com/baldwinboy/wagtail-daisIE/commit/93749b8e7a7b83be138530846ecee286d22fe2f0))

## [3.0.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v2.1.0...v3.0.0) (2026-10-07)


### Features

* add account context value for allauth URLs ([348f1ab](https://github.com/baldwinboy/wagtail-daisIE/commit/348f1ab8c83d53c9961102b1fddd217a0c02fc28))
* resolve context-bound dynamic styled links ([585d9c0](https://github.com/baldwinboy/wagtail-daisIE/commit/585d9c063247e193d0317b0f5ba7ded341a42315))


### Bug Fixes

* accept absolute paths in link and search URL blocks ([ef95ccf](https://github.com/baldwinboy/wagtail-daisIE/commit/ef95ccf0c45e1b775bfb74fe05597d7780224c19))
* return usable labels from get_draftail_font_families ([c31f209](https://github.com/baldwinboy/wagtail-daisIE/commit/c31f20990321edf059add050185f50c2dd470ac7))


### Documentation

* wire up and document draftail in the demo ([16e4304](https://github.com/baldwinboy/wagtail-daisIE/commit/16e4304ef67313d8be3323d37442aab82b70e10c))


### Miscellaneous Chores

* release 3.0.0 ([912e99b](https://github.com/baldwinboy/wagtail-daisIE/commit/912e99bff6a419e74036dce2b1ed4b3b546d97f0))

## [Unreleased]

### Features

* Built-in `account` context value exposing django-allauth account URLs
  (`{{ account.login_url }}`, `{{ account.signup_url }}`,
  `{{ account.password_reset_url }}`, …) in content fields and email
  templates.
* Context-bound (dynamic) styled links are resolved by `daisie_richtext` and
  the link destination block can store absolute paths such as
  `/accounts/login/`.
* `TabsBlock` tabs can carry an icon, a stable `key` (for `?tab=` links) and an
  audience, and their content stream now also accepts data-input, action and
  action-form blocks.
* New **Action form** block: a data-collecting form that POSTs its fields to a
  configured action, with inline / reload / navigate behaviour.
* htmx (`django-htmx`) progressive enhancement for feed filtering, layout,
  load-more, action forms and newsletter signup. Controlled by
  `WAGTAIL_DAISIE_HTMX` (default on) and `WAGTAIL_DAISIE_HTMX_VERSION`
  (default 2); `{% daisie_htmx %}` adds the script to a base template.
* **Reusable blocks**: save a designed section of page content (**Design →
  Reusable blocks**) and import it live into pages, forms, menus and feed item
  cards; a separate **Emails → Reusable content** library holds MJML sections.
* **Feed item variants**: give items alternate designs chosen by a per-instance
  condition — basic operators or a named rule registered in
  `WAGTAIL_DAISIE_FEED_CONDITIONS` (audience-style bridge).

### Bug Fixes

* Accordion items now scope their radio group per accordion, so opening one
  accordion no longer closes items in another.
* Feed layout toggles use per-block identifiers, fixing collisions when more
  than one feed is placed on a page.
* Feed "Load more" preserves the active filters and matches between the package
  and demo templates.
* The Cally calendar script is pinned to a released version
  (`https://unpkg.com/cally@0.9.2`).

* `get_draftail_font_families` now returns usable string labels, fixing the
  Draftail font-family picker.
* The menu search-box `search_url` default (`/search/`) is now valid.

## [2.1.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v2.0.0...v2.1.0) (2026-10-05)


### Features

* add context bindings ([3f180cf](https://github.com/baldwinboy/wagtail-daisIE/commit/3f180cf287d886035e62f07770aa20dcc3bfa598))
* add draftail_text_utils plugin ([2cb3134](https://github.com/baldwinboy/wagtail-daisIE/commit/2cb31344e023e04992fc4d58630d566a85188ae7))
* add email logic and filters ([ae267eb](https://github.com/baldwinboy/wagtail-daisIE/commit/ae267eb8135961df9b833debda8336db2b31a036))
* add email templates ([d612491](https://github.com/baldwinboy/wagtail-daisIE/commit/d612491d8c40ae2a166ce192130fcb622613d1ab))
* add file upload ([f140cc6](https://github.com/baldwinboy/wagtail-daisIE/commit/f140cc698a2c18972ede0271315b6d64ee4b533f))
* add filters ([065e551](https://github.com/baldwinboy/wagtail-daisIE/commit/065e55168beaece7b608fad806fa1792a7b2a94f))
* add secure paths and detail pages ([1399cbb](https://github.com/baldwinboy/wagtail-daisIE/commit/1399cbbcfdec9370405b4d68b72df24e4de90db7))
* add settings layout ([1e59ea4](https://github.com/baldwinboy/wagtail-daisIE/commit/1e59ea457e8aa7b47111258e005c6c83e878a01f))
* add table block ([cc183ca](https://github.com/baldwinboy/wagtail-daisIE/commit/cc183caba88416c2309fc3b3cd38d881348f1e67))
* enable form ordering ([80c872c](https://github.com/baldwinboy/wagtail-daisIE/commit/80c872c47b6825493a894d68a8564dc711c32d2d))
* reduce migration size ([1a52d5e](https://github.com/baldwinboy/wagtail-daisIE/commit/1a52d5e6c1e90dbc4e431c47db71dcebf9694a88))


### Bug Fixes

* add release please config ([1d9ae19](https://github.com/baldwinboy/wagtail-daisIE/commit/1d9ae1980c7bbaab967f81f81ac1f761a353edb3))
* add release please manifest ([5a1a162](https://github.com/baldwinboy/wagtail-daisIE/commit/5a1a162fcaa3c5da9202943f19c9a2b70d722084))
* add workflow call ([55ec604](https://github.com/baldwinboy/wagtail-daisIE/commit/55ec604d1ba5a6888fd8ab74f5c1cdc5e9523734))
* exclude migrations from linting ([4552da1](https://github.com/baldwinboy/wagtail-daisIE/commit/4552da1f9c101538faed07e052abb7636db1e62d))
* remove incompatible python version tests ([8d57403](https://github.com/baldwinboy/wagtail-daisIE/commit/8d574039a31ec7e3540c6c52b91b71a49235113f))
* remove incompatible wagtail version tests ([6c70d3b](https://github.com/baldwinboy/wagtail-daisIE/commit/6c70d3bab19f9dc71c71858f2d41df4d26d8c472))
* remove template check ([012d7a0](https://github.com/baldwinboy/wagtail-daisIE/commit/012d7a0d2bae565b74ab513461d90741be7d9a0b))

## [1.3.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v1.2.0...v1.3.0) (2026-10-05)


### Features

* add file upload ([f140cc6](https://github.com/baldwinboy/wagtail-daisIE/commit/f140cc698a2c18972ede0271315b6d64ee4b533f))
* add secure paths and detail pages ([1399cbb](https://github.com/baldwinboy/wagtail-daisIE/commit/1399cbbcfdec9370405b4d68b72df24e4de90db7))

## [1.2.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v1.1.0...v1.2.0) (2026-09-25)


### Features

* enable form ordering ([80c872c](https://github.com/baldwinboy/wagtail-daisIE/commit/80c872c47b6825493a894d68a8564dc711c32d2d))

## [2.0.0]

### Added

- **Rudimentary inline markup**: user-visible single-line text now renders
  `**bold**`, `_italic_`, `__underline__`, `~~strikethrough~~` and
  `[text](url)` (scheme allow-list) via `InlineMarkupBlock` and the
  `{% daisie_markup %}` tag; use the `daisie_strip_markup` filter for HTML
  attributes. See `docs/design-system.md`.
- **Admin-controlled `<main>` design**: `MainDesignBlock` on the theme
  (`DaisyUITheme.main_design`) and page (`StyledPageMixin.main_design`) sets the
  main container's layout (`column`/`row`/`grid`), spacing and background; the
  page value wins, and templates use `{% daisyui_main_attrs %}`.
- **Approval workflows**: settings-driven `WAGTAIL_DAISIE_APPROVAL_WORKFLOWS`
  converts a record once an editor flips its approval field, with an optional
  FK recording the result. See `docs/approval.md`.
- **Allauth page overrides**: `AllauthPageOverride` snippets let editors design
  allauth **account** pages (theme, background, page defaults, body with
  `auth_form`/`auth_field` blocks). Look-only; allauth owns fields and
  validation. See `docs/allauth-pages.md`.
- **`check_allauth_templates`** management command to detect/regenerate drift in
  the bundled allauth account template overrides.
- **Feed model properties help panel**: a `<details>` panel on the Feed editor
  listing the available properties and filters for the selected model.
- **Committed Tailwind + daisyUI stylesheet**: `daisie.css` is prebuilt from
  `tailwind/input.css` plus a generated safelist and served through staticfiles;
  `{% daisyui_styles %}` emits the render-blocking link and
  `ArbitraryCSSMiddleware` covers arbitrary colour utilities. Regenerate with
  `just build-css`. See `docs/assets.md`.
- **Background layers**: design backgrounds use `BackgroundStreamBlock`
  (solid/image/gradient) and render as an inline `block_style`; `TextBackgroundBlock`
  is retained for email components that only accept a colour.
- **Typography underline + states**: `underlines` (`text_decoration`), colour,
  thickness, and configurable `hover`/`active` states on every typography block.
- **Breadcrumbs block**: a placeable `BreadcrumbsBlock` (auto page trail or a
  manual list of crumbs with links/icons) for pages, form pages and allauth.
- **Menu design split + responsive menus**: `menu_design` styles the menu
  container independently of `item_design`; navbar renders a daisyUI
  **megamenu** on desktop, plus new `megamenu` and `dock` layouts.
- **MJML backgrounds per component**: backgrounds map only to the attributes a
  component supports (`background-color`/`container-background-color`/`inner-…`,
  images only on section/wrapper/hero); gradients are dropped.
- **allauth OTP + validator**: one-time-code fields render the daisyUI `otp`
  component and form fields carry `validator` states.
- **Component catalog**: new blocks for avatar, badge, kbd, divider, stat,
  countdown, skeleton, text-rotate, chat, timeline, diff, hover-gallery,
  hover-3d, stack, aura, indicator, mask, dropdown, swap, tabs, carousel,
  pagination, FAB, drawer, hero, filter, join and the four mockups.
- **Action** blocks are now a struct of a normal button subclass and an optional
  confirmation **alert**; the confirmation is added to Django messages and
  rendered by `{% daisie_messages %}`. Actions are available in pages, menus,
  feeds, calendars and cards.
- **Clickable cards**: a button or action inside a card can set *Make the parent
  card clickable* to stretch itself over the card.
- **MJML components**: accordion, carousel, column, group, hero, navbar, social
  and table, plus email-safe icons (`{% daisyui_email_icon %}`).
- **Theme persistence** (`{% daisyui_theme_script %}`) and cookie-aware
  django-allauth theming.
- **Email preview sample values**: previews now show a sample recipient,
  synthesised `payload.*` values and stubbed context models.
- **Form field** body block on `DaisieFormPage`, letting editors interleave
  form inputs with content blocks in any order. Inputs rendered outside the
  `<form>` are associated with it via `form="daisie-form"`.
- `payload.submission` in the form page landing context, exposing the stored
  `FormSubmission` data to `success_body` placeholders.
- **Configurable form field types**: register extra types for `DaisieFormPage`
  via `WAGTAIL_DAISIE_FORM_FIELD_TYPES` — a Django form field class (or a
  `(field, options) -> Field` factory), a widget and DaisyUI classes. Types
  marked `is_upload` accept a file; a required `handler` callable (per type or
  `WAGTAIL_DAISIE_FORM_UPLOAD_HANDLER`) decides where it is stored and returns
  the JSON-safe reference recorded in the submission. See `docs/forms.md`.
- **DaisyUI Editor Guide**: a multi-page guide in the admin help menu
  (Getting started, Concepts, How-to, Reference), covering themes, page blocks
  and design, menus, feeds, forms, notifications, icons, error pages and
  allauth. The block reference is generated from the registered blocks so it
  cannot drift.

### Changed

- **Split into per-feature apps** — `assets`, `menus`, `feeds`, `errors`,
  `notifications` (email + notifications), `allauth_ui` and `allauth_emails` —
  each with its own migrations/label. `notifications`, `allauth_ui` and
  `allauth_emails` are opt-in. Email moved from `emails/` into
  `notifications/`; `Feed` moved from `dynamic/` into `feeds/`. See the README
  for the app list and extras.
- Icons inherit the size and colour of their parent button.
- The image block hides `image`/`image_expression` based on the chosen source;
  image expressions use the canonical `{{ bread.image }}` form.
- The theme preview (`DaisyUITheme`) now loads the configured values.
- Form page bodies now accept form fields; any field not placed in the body is
  still rendered above the submit button, so existing pages are unaffected.
- Static choice lists are wrapped in `choicelist.ChoiceList`, so migrations
  store a short registry reference instead of every option; redundant `label`
  copy and long `help_text` were trimmed, and package and demo migrations were
  regenerated (~15% smaller, ~70% smaller than before choice compaction).
  Editing a choice list no longer produces a schema-only `AlterField`
  migration.
- **Blocks serialise by stable registry key** instead of a frozen `block_lookup`
  tree. Concrete blocks subclass `DaisieStructBlock`/`DaisieStreamBlock`
  (`base_blocks/compact.py`) and register under `<top_package>.<ClassName>` in
  `blockref.py`; migrations store
  `("wagtail_daisIE.blockref.RegisteredBlock", ["<key>"], {})`. One content
  field drops from ~390 lookup entries / ~90 KB to ~75 short entries, and
  `makemigrations` for all package apps now runs in seconds. Runtime (admin,
  revisions, previews, telepath, fixture loading via `load_initial_data`) is
  unchanged. See `docs/migrations.md`.
- The Bread chooser is hidden on the **Bread suggestions** snippet; the linked
  Bread is still set automatically by the approval workflow.

### Fixed

- Page/snippet designs with no background layer can be saved again
  (`BackgroundStreamBlock` is no longer required inside design composites).
- The image block's **Static image** / **From context** fields toggle as
  intended (added the missing Telepath adapter for `ImageBlock`).
- Page save/preview no longer fails with
  `MultiValueDictKeyError: 'body-count'`: `image_block.js` is now loaded through
  the `ImageBlock` adapter's media (after Wagtail's telepath runtime) instead of
  globally, so a script-order error can no longer leave the body StreamField
  widget uninitialised.
- Background-layer and audience block adapters no longer throw while rendering
  (`Cannot read properties of null (reading 'style')`); a thrown render aborted
  the StreamField child and dropped blocks when saving.
- Save-blocking field validation is fixed: `BooleanBlock`s are now optional
  (background layer *Repeat*, table zebra/pin rows and columns, link/button
  *Icon after*, menu *Logo after*), and fields that relied on the no-op
  `blank=True` (background position and gradient options, link/button/marquee/
  copyright/inline text) are now genuinely optional via `required=False`.
- Action buttons no longer raise
  `MultiValueDictKeyError: '…-destination-count'` when saving
  (`ActionButtonBlock` removes the inherited, unrendered destination stream).
- Approving a bread suggestion now creates the `Bread` (and its generated
  detail page) via an approval workflow.
- Gradient-shape choices render and the demo hero no longer collapses.
- Removed Django 7.0 `RemovedInDjango70Warning`s by configuring `MAILERS`.

### Removed

- **`LazyStreamField`** (and `src/wagtail_daisIE/fields.py`); model
  `StreamField`s are plain `wagtail.fields.StreamField` frozen into the owning
  app's migration.
- The precompiled `global.css`, the `npm run compile-global-css` step and the
  Tailwind `@source inline(...)` safelists (CSS is now compiled JIT).

### Breaking

- Add the new apps to `INSTALLED_APPS` (core, `assets`, `menus`, `feeds`,
  `errors`, plus the opt-in `notifications`/`allauth_ui`/`allauth_emails`) and
  run the regenerated migrations: moved models get new app labels and table
  names.
- `<main>` no longer ships hardcoded container classes; set
  `DaisyUITheme.main_design` (and optionally `StyledPageMixin.main_design`) or
  the container renders unstyled.
- **Migration regeneration:** package and demo migrations were regenerated for
  compact block serialization. Migration file names are unchanged and
  `StreamField` columns are `JSONField`, so the schema and existing content are
  unchanged; downstream projects should update the package and run
  `makemigrations --check --noinput`. Renaming or moving a registered block
  requires setting `Meta.migration_key` to its previous key first.

### Validation

- Saving a form page that places the same field more than once now raises a
  validation error on the body field.

## [1.1.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v1.0.0...v1.1.0) (2026-09-22)


### Features

* add context bindings ([3f180cf](https://github.com/baldwinboy/wagtail-daisIE/commit/3f180cf287d886035e62f07770aa20dcc3bfa598))
* add draftail_text_utils plugin ([2cb3134](https://github.com/baldwinboy/wagtail-daisIE/commit/2cb31344e023e04992fc4d58630d566a85188ae7))
* add email logic and filters ([ae267eb](https://github.com/baldwinboy/wagtail-daisIE/commit/ae267eb8135961df9b833debda8336db2b31a036))
* add email templates ([d612491](https://github.com/baldwinboy/wagtail-daisIE/commit/d612491d8c40ae2a166ce192130fcb622613d1ab))
* add filters ([065e551](https://github.com/baldwinboy/wagtail-daisIE/commit/065e55168beaece7b608fad806fa1792a7b2a94f))
* add settings layout ([1e59ea4](https://github.com/baldwinboy/wagtail-daisIE/commit/1e59ea457e8aa7b47111258e005c6c83e878a01f))
* add table block ([cc183ca](https://github.com/baldwinboy/wagtail-daisIE/commit/cc183caba88416c2309fc3b3cd38d881348f1e67))


### Bug Fixes

* add release please config ([1d9ae19](https://github.com/baldwinboy/wagtail-daisIE/commit/1d9ae1980c7bbaab967f81f81ac1f761a353edb3))
* add release please manifest ([5a1a162](https://github.com/baldwinboy/wagtail-daisIE/commit/5a1a162fcaa3c5da9202943f19c9a2b70d722084))
* add workflow call ([55ec604](https://github.com/baldwinboy/wagtail-daisIE/commit/55ec604d1ba5a6888fd8ab74f5c1cdc5e9523734))
* exclude migrations from linting ([4552da1](https://github.com/baldwinboy/wagtail-daisIE/commit/4552da1f9c101538faed07e052abb7636db1e62d))
* remove incompatible python version tests ([8d57403](https://github.com/baldwinboy/wagtail-daisIE/commit/8d574039a31ec7e3540c6c52b91b71a49235113f))
* remove incompatible wagtail version tests ([6c70d3b](https://github.com/baldwinboy/wagtail-daisIE/commit/6c70d3bab19f9dc71c71858f2d41df4d26d8c472))
* remove template check ([012d7a0](https://github.com/baldwinboy/wagtail-daisIE/commit/012d7a0d2bae565b74ab513461d90741be7d9a0b))

## [1.0.0] - 2026-09-16

### Added

- `base_blocks/` package of reusable design primitives (size, box, background,
  typography, link, audience, background layers) and a `block_css` pipeline that
  every themed block shares.
- `MenuItemDesignBlock` and `DaisyUIMenu.item_design`, letting editors set
  menu-wide font, colour, background, spacing and size defaults that cascade
  into every item while per-item settings still apply.
- `DaisyUIMenu.menu_theme` (falls back to the default theme) and a single
  `branding` field built from the `MenuBranding` block (logo and/or wordmark,
  optionally wrapped in a link).
- `font_family` selection on every `TypographyBlock`, populated from the current
  theme's font-family roles and rendered as `font-<role>`.
- Universal icon provider registry (Wagtail, Iconify, webfont, custom), an admin
  `DaisyUIIconSource` snippet, a `register_icon_providers` hook, and
  `{% daisyui_icon %}` / `{% daisyui_icon_assets %}` tags.
- Author docs (`docs/`) and a repo-local `wagtail-daisie` agent skill.
- Fixture-driven demo loader reading `demo/fixtures/content.json` and media,
  then seeding themes and menus programmatically.

### Changed

- Menus now reuse the same blocks as page bodies (`MENU_ITEM_BLOCKS` is a curated
  subset of the public blocks), with semantic DaisyUI navbar/footer/sidebar
  markup.
- `LinkDestinationBlock` is a custom `StreamBlock` nested directly inside
  `AbstractLinkBlock` (required on `LabelLinkBlock`/`InlineLinkBlock`).
- The demo project renders page `body` StreamFields and the bundled
  `{% daisyui_global_css %}` stylesheet instead of the Bootstrap UI.

### Removed

- Per-menu `bg_color`/`text_color`/`menu_size` and the branding model fields, in
  favour of `item_design` and the `branding` block.
- The legacy menu block classes (`MenuLinkBlock`, `MenuButtonBlock`, ...) and
  their templates, plus the unused `MenuBlock`.

### Fixed

- The package now imports and migrates cleanly on Django 6 (`CheckConstraint`
  `condition=`), with corrected block exports and a single squashed migration.
- Link destinations resolve through `link_url`/`link_is_active` for both
  `StreamValue` and legacy values.
- Background-layer blocks build CSS from the bound value rather than the block
  instance.

## [0.2.0](https://github.com/baldwinboy/wagtail-daisIE/compare/v0.1.3...v0.2.0) (2026-07-21)


### Features

* add draftail_text_utils plugin ([2cb3134](https://github.com/baldwinboy/wagtail-daisIE/commit/2cb31344e023e04992fc4d58630d566a85188ae7))

## [0.1.3](https://github.com/baldwinboy/wagtail-daisIE/compare/v0.1.2...v0.1.3) (2026-06-11)


### Bug Fixes

* add release please config ([1d9ae19](https://github.com/baldwinboy/wagtail-daisIE/commit/1d9ae1980c7bbaab967f81f81ac1f761a353edb3))
* add release please manifest ([5a1a162](https://github.com/baldwinboy/wagtail-daisIE/commit/5a1a162fcaa3c5da9202943f19c9a2b70d722084))
* add workflow call ([55ec604](https://github.com/baldwinboy/wagtail-daisIE/commit/55ec604d1ba5a6888fd8ab74f5c1cdc5e9523734))
* exclude migrations from linting ([4552da1](https://github.com/baldwinboy/wagtail-daisIE/commit/4552da1f9c101538faed07e052abb7636db1e62d))
* remove incompatible python version tests ([8d57403](https://github.com/baldwinboy/wagtail-daisIE/commit/8d574039a31ec7e3540c6c52b91b71a49235113f))
* remove incompatible wagtail version tests ([6c70d3b](https://github.com/baldwinboy/wagtail-daisIE/commit/6c70d3bab19f9dc71c71858f2d41df4d26d8c472))
* remove template check ([012d7a0](https://github.com/baldwinboy/wagtail-daisIE/commit/012d7a0d2bae565b74ab513461d90741be7d9a0b))

## [0.1.2](https://github.com/baldwinboy/wagtail-daisIE/compare/v0.1.1...v0.1.2) (2026-06-10)


### Bug Fixes

* remove incompatible wagtail version tests ([6c70d3b](https://github.com/baldwinboy/wagtail-daisIE/commit/6c70d3bab19f9dc71c71858f2d41df4d26d8c472))

## [0.1.1](https://github.com/baldwinboy/wagtail-daisIE/compare/v0.1.0...v0.1.1) (2026-06-10)


### Bug Fixes

* remove incompatible python version tests ([8d57403](https://github.com/baldwinboy/wagtail-daisIE/commit/8d574039a31ec7e3540c6c52b91b71a49235113f))

## 0.1.0 (2026-06-09)


### Bug Fixes

* add release please config ([1d9ae19](https://github.com/baldwinboy/wagtail-daisIE/commit/1d9ae1980c7bbaab967f81f81ac1f761a353edb3))
* add release please manifest ([5a1a162](https://github.com/baldwinboy/wagtail-daisIE/commit/5a1a162fcaa3c5da9202943f19c9a2b70d722084))
* add workflow call ([55ec604](https://github.com/baldwinboy/wagtail-daisIE/commit/55ec604d1ba5a6888fd8ab74f5c1cdc5e9523734))
* exclude migrations from linting ([4552da1](https://github.com/baldwinboy/wagtail-daisIE/commit/4552da1f9c101538faed07e052abb7636db1e62d))
* remove template check ([012d7a0](https://github.com/baldwinboy/wagtail-daisIE/commit/012d7a0d2bae565b74ab513461d90741be7d9a0b))

<!-- TEMPLATE - keep below to copy for new releases -->
<!--


## [x.y.z] - YYYY-MM-DD

### Added

- ...

### Changed

- ...

### Removed

- ...

-->
