from pathlib import Path

import pytest

from run import read_submission


@pytest.mark.parametrize("text", [
    '{"kp": 0.04, "kp": 0.05}',
    '{"kp": NaN}',
    '{"kp": 1e999}',
    '[1, 2]',
])
def test_invalid_submission_is_rejected_before_grading(tmp_path: Path, text: str):
    candidate = tmp_path / "candidate.json"
    candidate.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        read_submission(candidate)


def test_valid_submission_keeps_parameter_names_and_numeric_values(tmp_path: Path):
    candidate = tmp_path / "candidate.json"
    candidate.write_text('{"r_ohm": 12000, "c_nf": 82}', encoding="utf-8")
    assert read_submission(candidate) == {"r_ohm": 12000, "c_nf": 82}
