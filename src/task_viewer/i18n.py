"""Idioma da interface: detecta o do sistema e traduz com gettext.

O texto-fonte é o inglês; o que não tiver tradução aparece nele. Traduções em `locale/`.
"""

from __future__ import annotations

import gettext
import locale
import os
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path

DOMAIN = "task_viewer"
LOCALE_DIR = Path(__file__).parent / "locale"
SOURCE = "en"
_CATALOGS = {"en": SOURCE, "c": SOURCE, "posix": SOURCE, "pt": "pt_BR", "es": "es"}
_VARIABLES = ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")

_active: gettext.NullTranslations = gettext.NullTranslations()


def _windows_language() -> str | None:
    """Idioma de exibição do Windows (ex.: `pt_BR`); None nos outros sistemas."""
    if sys.platform != "win32":
        return None
    import ctypes

    return locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())


def system_languages(environ: Mapping[str, str] | None = None) -> list[str]:
    """Idiomas de exibição preferidos, na ordem do gettext; o Windows entra se faltarem."""
    environ = os.environ if environ is None else environ
    for name in _VARIABLES:
        if value := environ.get(name):
            return value.split(":")
    windows = _windows_language()
    return [windows] if windows else []


def resolve(languages: Iterable[str]) -> str:
    """Primeiro idioma suportado da lista, sem olhar a região; nenhum → inglês."""
    for language in languages:
        base = language.replace("-", "_").split(".")[0].split("@")[0].split("_")[0]
        if catalog := _CATALOGS.get(base.casefold()):
            return catalog
    return SOURCE


def activate(language: str | None = None) -> str:
    """Passa a traduzir para `language` (padrão: o idioma do sistema) e o devolve."""
    global _active
    language = language or resolve(system_languages())
    if language == SOURCE:
        _active = gettext.NullTranslations()
    else:
        _active = gettext.translation(DOMAIN, LOCALE_DIR, [language], fallback=True)
    return language


def _(message: str) -> str:
    return _active.gettext(message) if message else ""  # gettext("") devolve o cabeçalho


def ngettext(singular: str, plural: str, n: int) -> str:
    return _active.ngettext(singular, plural, n)


def N_(message: str) -> str:
    """Só marca o texto para extração; quem exibe chama `_()`."""
    return message
