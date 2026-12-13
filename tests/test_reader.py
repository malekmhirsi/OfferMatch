from offermatch.reader import read_offer


def test_read_offer_utf8(tmp_path):
    offer = tmp_path / "offer.txt"
    offer.write_text("Stage Python", encoding="utf-8")
    assert read_offer(offer) == "Stage Python"


def test_read_offer_missing_file(tmp_path):
    try:
        read_offer(tmp_path / "missing.txt")
    except FileNotFoundError as exc:
        assert "introuvable" in str(exc)
    else:
        raise AssertionError("missing file should fail")
