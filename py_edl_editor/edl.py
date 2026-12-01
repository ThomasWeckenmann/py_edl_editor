"""Read and write CMX 3600 style EDLs.

Trimmed from the MIT-licensed edl library 0.1.11 by Simon Hargreaves
(https://pypi.org/project/edl/), keeping only what the editor uses. The parsing
rules and the written format match that library. See LICENSE-edl.
"""

# pylint: disable=too-few-public-methods,too-many-instance-attributes

# Import built-in modules
import re

# Import third-party modules
from timecode import Timecode  # type: ignore

_TC = r"\d{1,2}:\d{1,2}:\d{1,2}[:;]\d{1,3}"
_EVENT_RE = re.compile(
    r"(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S*)\s+"
    + r"\s+".join("({0})".format(_TC) for _ in range(4))
)
_TITLE_RE = re.compile(r"TITLE: (.+)")
_EFFECT_RE = re.compile(r"EFFECTS NAME IS(\s+)(.+)")
_NAME_RE = re.compile(r"\*\s*FROM CLIP NAME:(\s+)(.+)")
_SOURCE_RE = re.compile(r"\*\s*SOURCE FILE:(\s+)(.+)")
_TIMEWARP_RE = re.compile(
    r"M2\s+(\w+)\s+(\-*\d+\.\d+)\s+(\d+:\d+:\d+[\:\;]\d+)"
)
_COMMENT_RE = re.compile(r"\*\s*(.+)")
_COMMENT_NAME_RE = re.compile(r"\*\s+FROM\s+CLIP\s+NAME:\s+(.+)")
# Transition codes that can carry an effect name: cut, dissolve, key, wipe.
_TRANSITION_RE = re.compile(r"[CDK]$|W\d+")


class Edl:
    """An EDL: its title, frame rate and events."""

    def __init__(self, fps):
        """Initialize an empty EDL.

        Args:
            fps (str): Frame rate, such as "24" or "29.97".

        """
        self.fps = fps
        self.title = ""
        self.events = []

    def to_string(self):
        """Return the EDL in EDL file format, without a final newline."""
        lines = ["TITLE: {0}".format(self.title), ""]
        lines.extend(event.to_string() for event in self.events)
        return "\n".join(lines)


class Timewarp:
    """An M2 motion effect attached to an event."""

    def __init__(self, reel, warp_fps, tc, fps):
        """Initialize the timewarp from the values of its M2 line."""
        self.reel = reel
        self.warp_fps = float(warp_fps)
        self.timecode = Timecode(fps, tc)

    def to_string(self):
        """Return the timewarp as an M2 line."""
        return "M2   {0:<8} {1} {2:>32} ".format(
            self.reel, self.warp_fps, str(self.timecode)
        )


class Event:
    """One event line of an EDL with the lines that belong to it."""

    def __init__(self, values, fps):
        """Initialize the event from the fields of its event line.

        Args:
            values (tuple): num, reel, track, tr_code, aux and the source and
                record start and end timecodes, as strings.
            fps (str): Frame rate for the timecodes.

        """
        self.num, self.reel, self.track, self.tr_code, self.aux = values[:5]
        tcs = [Timecode(fps, value) for value in values[5:]]
        self.src_start_tc, self.src_end_tc = tcs[0], tcs[1]
        self.rec_start_tc, self.rec_end_tc = tcs[2], tcs[3]
        self.effect = None
        self.timewarp = None
        self.clip_name = None
        self.source_file = None
        self.comments = []

    def to_string(self):
        """Return the event line followed by its effect, comments and M2."""
        text = "{0:<6} {1:<32} {2:<5} {3:<3} {4:<4} {5} {6} {7} {8}\n".format(
            self.num or "",
            self.reel or "",
            self.track or "",
            self.tr_code or "",
            self.aux or "",
            self.src_start_tc,
            self.src_end_tc,
            self.rec_start_tc,
            self.rec_end_tc,
        )
        if self.effect is not None:
            text += "EFFECTS NAME IS {0}\n".format(self.effect)
        if self.comments:
            text += "\n".join(self.comments) + "\n"
        if self.timewarp:
            text += self.timewarp.to_string() + "\n"
        return text


def parse(lines, fps):
    """Parse EDL lines and return an Edl.

    Args:
        lines (iterable): Lines of the EDL file, or the whole file as a str.
        fps (str): Frame rate, such as "24" or "29.97".

    Returns:
        Edl: The parsed EDL.

    """
    if isinstance(lines, str):
        lines = lines.splitlines(True)
    edl = Edl(fps)
    for line in lines:
        _parse_line(edl, line)
    return edl


def _parse_line(edl, line):
    """Apply one EDL line to the EDL.

    Every rule is tried on every line in this order, as the original library
    did, so a line can both set a field and be kept as a comment.
    """
    match = _TITLE_RE.search(line)
    if match:
        edl.title = match.group(1).strip()
    match = _EVENT_RE.search(line.strip())
    if match:
        values = tuple(value.strip() for value in match.groups())
        edl.events.append(Event(values, edl.fps))
    event = edl.events[-1] if edl.events else None
    effect = _EFFECT_RE.search(line)
    timewarp = _TIMEWARP_RE.search(line)
    # The original library failed on these lines; saving would drop them.
    if effect and not (event and _TRANSITION_RE.match(event.tr_code)):
        raise ValueError(
            "EDL effect line without a cut, dissolve, wipe or key event: "
            + line.strip()
        )
    if timewarp and not event:
        raise ValueError("EDL M2 line before the first event: " + line.strip())
    if not event:
        return
    if effect:
        event.effect = effect.group(2).strip()
    match = _NAME_RE.search(line)
    if match:
        event.clip_name = match.group(2).strip()
    match = _SOURCE_RE.search(line)
    if match:
        event.source_file = match.group(2).strip()
    if timewarp:
        event.timewarp = Timewarp(*timewarp.groups(), edl.fps)
    match = _COMMENT_RE.search(line)
    if match:
        event.comments.append("* " + match.group(1))
        match = _COMMENT_NAME_RE.search(line)
        if match:
            event.clip_name = match.group(1).strip()
