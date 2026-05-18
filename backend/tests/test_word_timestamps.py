import json

from app.core.word_timestamps import parse_edge_subtitles


def test_parse_word_timestamps(tmp_path):
    path = tmp_path / "subs.json"
    path.write_text(json.dumps([{"text": "你", "offset": 0, "duration": 1000000}]), encoding="utf-8")
    words = parse_edge_subtitles(path)
    assert words[0].text == "你"
    assert words[0].end > words[0].start

