import io
import json
import tarfile

from tatoeba_examples.pipeline import run_pipeline


def _write_export(tmp_path, name: str, rows: list[str]) -> None:
    data = "".join(f"{row}\n" for row in rows).encode()
    with tarfile.open(tmp_path / f"{name}.tar.bz2", "w:bz2") as tar:
        info = tarfile.TarInfo(f"{name}.csv")
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))


def test_only_a_given_rating_is_a_user_skill(tmp_path):
    _write_export(
        tmp_path,
        "sentences_detailed",
        [
            "1\teng\tRated five.\tfive\t\\N\t\\N",
            "2\teng\tRated zero.\tzero\t\\N\t\\N",
            "3\teng\tNot rated.\tunrated\t\\N\t\\N",
            "4\teng\tNo language listed.\tunlisted\t\\N\t\\N",
        ],
    )
    _write_export(tmp_path, "user_languages", ["eng\t5\tfive\t", "eng\t0\tzero\t", "eng\t\\N\tunrated\t"])
    _write_export(tmp_path, "links", [])
    _write_export(tmp_path, "sentences_with_audio", [])
    (tmp_path / "users_sentences.csv").write_text("")

    bank_dir = run_pipeline(["eng"], None, False, str(tmp_path), str(tmp_path / "out"))["eng"]
    stats = {
        entry["sentence"]: entry["stats"]
        for bank in bank_dir.glob("example_bank_*.json")
        for entry in json.loads(bank.read_text(encoding="utf-8"))
    }

    assert stats == {
        "Rated five.": [{"statName": "user_skill", "value": 5}],
        "Rated zero.": [{"statName": "user_skill", "value": 0}],
        "Not rated.": [],
        "No language listed.": [],
    }
