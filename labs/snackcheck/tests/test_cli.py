from snackcheck.cli import main


def test_check_prints_the_verdict(capsys):
    assert main(["check", "00091201"]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0] == "Jaggery [00091201], food: LIMIT"


def test_unknown_code(capsys):
    assert main(["check", "12345"]) == 2
    assert "no product with code 12345" in capsys.readouterr().err
