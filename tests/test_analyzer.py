from codeguard.analyzer import analyze, auto_fix


def rules(code):
    return {i.rule for i in analyze(code)}


def test_detects_common_bugs():
    with open("sample.py") as f:
        found = rules(f.read())
    assert {"hardcoded-secret", "mutable-default", "none-compare",
            "eval-exec", "bare-except", "zero-division"} <= found


def test_clean_code():
    assert analyze("x = 1\n") == []


def test_syntax_error():
    assert rules("def f(:\n") == {"syntax-error"}


def test_auto_fix():
    assert auto_fix("if a != None:\n    pass\n") == "if a is not None:\n    pass\n"
