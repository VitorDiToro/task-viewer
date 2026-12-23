import pytest

from task_viewer import i18n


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
