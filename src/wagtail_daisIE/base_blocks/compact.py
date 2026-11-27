"""Compact block serialization for migrations.

Wagtail freezes declarative ``StructBlock``/``StreamBlock`` subclasses into
migration ``block_lookup`` tables by expanding every child recursively, which
makes this package's migrations enormous and slow to autodetect. These bases
instead serialise a declarative block as a stable registry key, resolved at load
by :class:`wagtail_daisIE.blockref.RegisteredBlock`. This mirrors
:class:`wagtail_daisIE.choicelist.ChoiceList`, which keeps choices out of
migrations the same way.

Only declarative instances are keyed; anything built with explicit
``local_blocks``/arguments falls back to Wagtail's expanded form, so
parameterised blocks cannot be reconstructed wrong.

Runtime behaviour (admin, revisions, telepath, rendering, data loading) is
untouched: ``StreamField.deconstruct`` is the only caller, and it is used solely
by the migration autodetector and ``migrate``.
"""

from contextvars import ContextVar

from wagtail import blocks
from wagtail.blocks.base import DeclarativeSubBlocksMetaclass

from wagtail_daisIE.blockref import register_block

from .groups import group_rank
from .storage import SparseStructValueMixin


#: Memoised ``check()`` results for the block walk currently in progress.
#:
#: Wagtail's ``StreamBlock.check``/``StructBlock.check``/``ListBlock.check``
#: recurse through ``child_blocks`` with no memoisation, so a leaf instance
#: shared by *N* parents is re-checked *N* times. This package's palette shares
#: instances heavily, which makes a single ``StreamField.check`` visit millions
#: of nodes. The cache is scoped to one outermost walk (it is a ContextVar, so
#: it is per-thread and per-task) and keyed by object identity plus the ``field``
#: argument Wagtail passes, since results are field-dependent.
_CHECK_CACHE: ContextVar[dict[tuple[int, int], list] | None] = ContextVar(
    "wagtail_daisIE_block_check_cache", default=None
)


class CompactBlockMetaclass(DeclarativeSubBlocksMetaclass):
    """Register every concrete block under a path-independent key."""

    def __new__(mcs, name, bases, attrs):
        # Mixins can declare child blocks (for example the shared field-layout
        # field). Wagtail's metaclass only collects what is in ``attrs``, so the
        # declarations are injected before class creation.
        injected = {}
        for base in bases:
            for key, block_class, kwargs in base.__dict__.get("injected_blocks", ()):
                injected.setdefault(key, (block_class, kwargs))
        for key, (block_class, kwargs) in injected.items():
            if key not in attrs:
                attrs[key] = block_class(**kwargs)

        cls = super().__new__(mcs, name, bases, attrs)
        # The compact bases themselves are not serialisable blocks. ``Meta`` has
        # already been popped and rebuilt as ``_meta_class`` by now.
        if cls.__module__ == "wagtail_daisIE.base_blocks.compact":
            return cls
        meta = getattr(cls, "_meta_class", None)
        key = getattr(meta, "migration_key", None)
        if not key:
            key = f"{cls.__module__.split('.')[0]}.{cls.__name__}"
        register_block(key, cls)
        cls._migration_key = key
        return cls


class CompactBlockMixin:
    @property
    def _is_declarative(self):
        args, kwargs = self._constructor_args
        return not args and not kwargs

    def deconstruct_with_lookup(self, lookup):
        if self._is_declarative:
            return (
                "wagtail_daisIE.blockref.RegisteredBlock",
                [self._migration_key],
                {},
            )
        return super().deconstruct_with_lookup(lookup)

    def check(self, **kwargs):
        """Return this block's check errors, computed once per instance.

        Results are cached for the duration of the outermost ``check`` call so
        shared child instances are validated once rather than once per path.
        """
        cache = _CHECK_CACHE.get()
        outermost = cache is None
        if outermost:
            cache = {}
            token = _CHECK_CACHE.set(cache)
        try:
            key = (id(self), id(kwargs.get("field")))
            if key not in cache:
                cache[key] = super().check(**kwargs)
            return cache[key]
        finally:
            if outermost:
                _CHECK_CACHE.reset(token)


class DaisieStructBlock(
    SparseStructValueMixin,
    CompactBlockMixin,
    blocks.StructBlock,
    metaclass=CompactBlockMetaclass,
):
    pass


class DaisieStreamBlock(
    CompactBlockMixin, blocks.StreamBlock, metaclass=CompactBlockMetaclass
):
    def grouped_child_blocks(self):
        groups = super().grouped_child_blocks()
        return sorted(groups, key=lambda item: group_rank(item[0]))
