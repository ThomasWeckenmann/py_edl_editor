"""Tests for reading and saving EDLs.

Version 0.2.2 with the former edl library saved the cut-only EDLs unchanged
and wrote the files in files/saved for the others, so these tests check that
saved EDLs stay byte-for-byte the same, apart from the platform's line endings.
"""

# Import built-in modules
import os

# Import third-party modules
import pytest
from cdl_convert import correction  # type: ignore

# Import local modules
from py_edl_editor import edl as edl_format
from py_edl_editor.cdl_tools import _import_cdls
from py_edl_editor.edl_parser import parse_edl
from py_edl_editor.edl_parser import write_edl
from py_edl_editor.tc_tools import add_handles_to_edl

FILES = os.path.join(os.path.dirname(__file__), "files")


def _save(edl, path):
    """Save the EDL as the Save button does."""
    for event in edl.events:
        for index, comment in enumerate(event.comments):
            if "* FROM CLIP NAME:" in comment:
                event.comments[index] = "* FROM CLIP NAME: {0}".format(
                    event.clip_name
                )
    write_edl(edl, path)


def _read(path):
    """Return the file's bytes with line endings as on Linux and macOS.

    Saving writes the platform's line endings, so CRLF on Windows.
    """
    with open(path, "rb") as edl_file:
        return edl_file.read().replace(b"\r\n", b"\n")


@pytest.mark.parametrize(
    "name, fps, expected",
    [
        ("edl_with_gaps", "24", "edl_with_gaps"),
        ("edl_with_gaps_start0", "24", "edl_with_gaps_start0"),
        (
            "edl_with_gaps_start0_plus_handles",
            "24",
            "edl_with_gaps_start0_plus_handles",
        ),
        ("edl_without_gaps", "24", "edl_without_gaps"),
        ("edl_2997_transitions", "29.97", "saved/edl_2997_transitions"),
    ],
)
def test_open_and_save_matches_previous_version(tmp_path, name, fps, expected):
    """Opening and saving an EDL writes what version 0.2.2 wrote."""
    saved = tmp_path / "saved.edl"
    _save(parse_edl(os.path.join(FILES, name + ".edl"), fps), saved)
    assert _read(saved) == _read(os.path.join(FILES, expected + ".edl"))
    # Saving again after reopening changes nothing.
    resaved = tmp_path / "resaved.edl"
    _save(parse_edl(str(saved), fps), resaved)
    assert _read(resaved) == _read(saved)


def test_edit_save_and_reopen(tmp_path):
    """Edits to names, reels, CDLs and timecodes survive saving."""
    edl = parse_edl(os.path.join(FILES, "edl_2997_transitions.edl"), "29.97")
    edl.events[0].clip_name = "shot a edited"
    edl.events[0].reel = "A001C003_V2"
    correction.ColorCorrection.members = {}
    cdl = correction.ColorCorrection("A001C003_V2")
    cdl.slope = (1.1, 1.0, 0.9)
    cdl.offset = (0.01, 0.0, -0.01)
    cdl.power = (1.0, 1.0, 1.2)
    cdl.sat = 0.8
    _import_cdls(edl, [cdl])
    edl = add_handles_to_edl(edl, 5)

    saved = tmp_path / "saved.edl"
    _save(edl, saved)
    expected = os.path.join(FILES, "saved", "edl_2997_transitions_edited.edl")
    assert _read(saved) == _read(expected)

    reopened = parse_edl(str(saved), "29.97")
    first, dissolve, wipe = (reopened.events[i] for i in (0, 2, 3))
    assert first.reel == "A001C003_V2"
    assert first.clip_name == "shot a edited"
    assert first.source_file == "A001C003.mov"
    assert [str(value) for value in first.cdl.slope] == ["1.1", "1.0", "0.9"]
    assert str(first.cdl.sat) == "0.8"
    assert (first.loc_color, first.loc_name) == ("RED", "first locator")
    assert str(first.rec_start_tc) == "00:59:57;25"
    assert (dissolve.tr_code, dissolve.aux, dissolve.effect) == (
        "D",
        "030",
        "CROSS DISSOLVE",
    )
    assert dissolve.timewarp.warp_fps == 48.0
    assert (wipe.tr_code, wipe.clip_name) == ("W001", "shot c")


@pytest.mark.parametrize(
    "lines",
    [
        "EFFECTS NAME IS CROSS DISSOLVE\n",
        "M2   A001     048.0                01:00:00:00\n",
        "001 A001 V X 01:00:00:00 01:00:01:00 01:00:00:00 01:00:01:00\n"
        "EFFECTS NAME IS CROSS DISSOLVE\n",
    ],
)
def test_misplaced_effect_and_m2_lines_are_rejected(lines):
    """An effect or M2 line without an event it can belong to is an error."""
    with pytest.raises(ValueError, match="EDL (effect|M2) line"):
        edl_format.parse("TITLE: Broken\n\n" + lines, "24")
