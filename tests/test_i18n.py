import gettext
from pathlib import Path
from string import Formatter

import pytest
from babel.messages.extract import extract_from_dir
from babel.messages.pofile import read_po

from task_viewer import i18n

TRANSLATIONS = ["pt_BR", "es"]
FORMAT_TERMS = ["To Do", "In Progress", "Done", "Refused", "Status", "Child of", "Description"]


@pytest.mark.parametrize(
    ("environ", "expected"),
    [
        ({"LANG": "pt_BR.UTF-8"}, "pt_BR"),
        ({"LANG": "pt_PT.UTF-8"}, "pt_BR"),
        ({"LANG": "es_MX.UTF-8"}, "es"),
        ({"LANG": "es_ES@euro"}, "es"),
        ({"LANG": "en_US.UTF-8"}, "en"),
        ({"LANG": "fr_FR.UTF-8"}, "en"),
        ({"LANG": "C.UTF-8"}, "en"),
        ({"LANG": "POSIX"}, "en"),
        ({"LANG": "en_US.UTF-8", "LC_TIME": "pt_BR.UTF-8", "LC_CTYPE": "pt_BR.UTF-8"}, "en"),
        ({"LANG": "en_US.UTF-8", "LC_MESSAGES": "es_AR.UTF-8"}, "es"),
        ({"LANG": "es_ES.UTF-8", "LC_MESSAGES": "es_ES.UTF-8", "LC_ALL": "pt_BR.UTF-8"}, "pt_BR"),
        ({"LANG": "en_US.UTF-8", "LANGUAGE": "pt_BR"}, "pt_BR"),
        ({"LANG": "en_US.UTF-8", "LANGUAGE": ""}, "en"),
        ({"LANG": "en_US.UTF-8", "LANGUAGE": "fr:es"}, "es"),
        ({"LANG": "pt_BR.UTF-8", "LANGUAGE": "en:pt_BR"}, "en"),
        ({"LANG": "pt-BR"}, "pt_BR"),
        ({"LANG": "est_EE.UTF-8"}, "en"),
    ],
)
def test_language_follows_the_environment(environ, expected):
    assert i18n.resolve(i18n.system_languages(environ)) == expected


@pytest.mark.parametrize(
    ("windows", "expected"), [("pt_BR", "pt_BR"), ("es_CL", "es"), (None, "en")]
)
def test_windows_display_language_is_used_without_variables(monkeypatch, windows, expected):
    monkeypatch.setattr(i18n, "_windows_language", lambda: windows)
    assert i18n.resolve(i18n.system_languages({})) == expected
    assert i18n.resolve(i18n.system_languages({"LANG": "en_US.UTF-8"})) == "en"


def test_windows_language_never_fails():
    lang = i18n._windows_language()  # None fora do Windows
    assert lang is None or isinstance(lang, str)


def test_activate_defaults_to_the_system_language(monkeypatch):
    monkeypatch.setenv("LANGUAGE", "es")
    assert i18n.activate() == "es"
    assert i18n.activate("en") == "en"


@pytest.mark.parametrize("language", ["en", "pt_BR", "es"])
def test_unknown_message_falls_back_to_english(language):
    i18n.activate(language)
    missing = "not in any catalog"
    assert i18n._(missing) == missing
    assert i18n._("") == ""
    assert [i18n.ngettext("one x", "many x", n) for n in (1, 2)] == ["one x", "many x"]


# ---- catálogos -----------------------------------------------------------------
# Falhou? Veja "Translations" no README: extrair, atualizar, traduzir e compilar.


def catalog_dir(language):
    return i18n.LOCALE_DIR / language / "LC_MESSAGES"


@pytest.fixture(params=TRANSLATIONS)
def po(request):
    with (catalog_dir(request.param) / "task_viewer.po").open("rb") as fh:
        return read_po(fh, locale=request.param)


def as_tuple(value):
    return value if isinstance(value, tuple) else (value,)


def fields(text):
    return {field for _, field, *_ in Formatter().parse(text) if field}


def test_catalog_has_exactly_the_messages_in_the_code(po):
    source = {message for _, _, message, *_ in extract_from_dir(Path(i18n.__file__).parent)}
    assert source, "nenhum texto extraído"
    translated = {message.id for message in po if message.id}
    assert source - translated == set(), "falta no .po"
    assert translated - source == set(), "sobra no .po"
    assert not po.obsolete


def test_every_message_is_translated_and_reviewed(po):
    for message in po:
        if message.id:
            assert all(as_tuple(message.string)), f"sem tradução: {message.id}"
            assert not message.fuzzy, f"tradução a revisar: {message.id}"


def test_translations_keep_the_fields(po):
    for message in po:
        if message.id:
            for text in as_tuple(message.string):
                assert fields(text) == fields(as_tuple(message.id)[-1]), message.id


def test_format_terms_are_not_translated(po):
    ids = {text for message in po for text in as_tuple(message.id)}
    assert ids.isdisjoint(FORMAT_TERMS)


def test_compiled_catalog_matches_the_po(po):
    with (catalog_dir(str(po.locale)) / "task_viewer.mo").open("rb") as fh:
        compiled = gettext.GNUTranslations(fh)
    for message in po:
        if not message.id:
            continue
        if isinstance(message.id, tuple):
            numbers = [next(n for n in range(100) if compiled.plural(n) == i) for i in (0, 1)]
            assert message.string == tuple(compiled.ngettext(*message.id, n) for n in numbers)
        else:
            assert compiled.gettext(message.id) == message.string
    ids = {key[0] if isinstance(key, tuple) else key for key in compiled._catalog if key}
    assert ids == {as_tuple(message.id)[0] for message in po if message.id}
