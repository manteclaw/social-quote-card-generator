#!/usr/bin/env python3
"""Self-tests for social_quote_card.py — no network needed."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from PIL import Image

import social_quote_card as sqc


def test_parse_stats_ok():
    assert sqc.parse_stats(["Posts: 128", "Streak: 14d"]) == {"Posts": "128", "Streak": "14d"}


def test_parse_stats_rejects_missing_colon():
    try:
        sqc.parse_stats(["no colon here"])
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_extract_title_uses_first_line():
    title, body = sqc.extract_title("My Title\n\nBody text here.")
    assert title == "My Title"
    assert body == "Body text here."


def test_extract_title_respects_explicit_title():
    title, body = sqc.extract_title("Some text", title="Given")
    assert title == "Given" and body == "Some text"


def test_extract_title_skips_list_first_line():
    title, _ = sqc.extract_title("- just a bullet")
    assert title == "Quote"


def test_render_png(tmp_path=None):
    import tempfile
    out = Path(tempfile.mkdtemp()) / "card.png"
    result = sqc.generate_card("Hello world.\n\n- one\n- two", title="Test",
                               stats={"A": "1"}, out_path=out)
    assert Path(result).exists()
    with Image.open(out) as img:
        assert img.size == (1200, 630)
        assert img.mode == "RGB"


def test_render_custom_size():
    import tempfile
    out = Path(tempfile.mkdtemp()) / "small.png"
    sqc.generate_card("Hi", title="T", out_path=out, width=800, height=418)
    with Image.open(out) as img:
        assert img.size == (800, 418)


def test_main_test_mode(tmp_path=None):
    import tempfile
    out = Path(tempfile.mkdtemp()) / "t.png"
    assert sqc.main(["--test", "--out", str(out)]) == 0
    assert out.exists()


def test_main_no_text_is_error():
    assert sqc.main(["--text", ""]) == 1


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"{len(tests) - failed}/{len(tests)} passed")
    raise SystemExit(1 if failed else 0)
