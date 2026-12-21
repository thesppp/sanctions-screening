from src.names import normalize_name


def test_lowercase():
    assert normalize_name("IVANOV") == "ivanov"


def test_strips_accents():
    assert normalize_name("José María") == "jose maria"
    assert normalize_name("Jonas Žukauskas") == "jonas zukauskas"


def test_special_letters():
    assert normalize_name("Paweł Kowalski") == "pawel kowalski"


def test_punctuation_becomes_space():
    assert normalize_name("Jean-Pierre O'Neil") == "jean pierre o neil"


def test_collapses_spaces():
    assert normalize_name("  Sergei   Petrovich  IVANOV ") == "sergei petrovich ivanov"


def test_empty_name():
    assert normalize_name("") == ""
