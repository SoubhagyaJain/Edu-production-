"""A seekable event timeline for labeled transfers and persistent readouts."""

from itertools import combinations, pairwise

from .art import BG, C, M, P, R, W, clamp, cue_time, motion_path, smooth


def initial(fields):
    return {
        name: (field["initial"], field.get("color", W))
        for name, field in fields.items()
    }


def validate(spec, beat_ids):
    fields = spec["fields"]
    state = initial(fields)
    for name, field in fields.items():
        x, y = field["xy"]
        if min(x, 720 - x) < field["width"] / 2 + 10 or not 260 <= y <= 1060:
            raise ValueError("Field outside the stage: " + name)
    for a, b in combinations(fields.values(), 2):
        x, y = a["xy"]
        u, v = b["xy"]
        if abs(y - v) < 48 and abs(x - u) < (a["width"] + b["width"]) / 2:
            raise ValueError("Overlapping interaction fields")
    for i, event in enumerate(spec["events"]):
        if event["at"].split(".")[0] not in beat_ids:
            raise ValueError("Unknown event beat " + event["at"])
        changes = event.get("set", {})
        expected = event.get("expect", {})
        used = set(changes) | set(expected) | set(event.get("focus", ()))
        if unknown := used - fields.keys():
            raise ValueError(f"Event {i} references unknown fields {sorted(unknown)}")
        if event.get("meter") and not event.get("focus"):
            raise ValueError("A meter needs a focused field")
        if packet := event.get("send"):
            if packet.get("lost") and changes:
                raise ValueError("A lost message cannot commit field changes")
            if any(a == b for a, b in pairwise(packet["points"])):
                raise ValueError("Duplicate route endpoint")
            if any(
                not (52 <= x <= 668 and 252 <= y <= 1060) for x, y in packet["points"]
            ):
                raise ValueError("Route outside the stage")
        for name, value in expected.items():
            if state[name][0] != value:
                raise ValueError(
                    f"Event {i} expected {name}={value}, found {state[name][0]}"
                )
        apply(state, event)


def apply(state, event):
    for field, value in event.get("set", {}).items():
        state[field] = value, event.get("color", C)


def schedule(spec, timeline):
    """Resolve once after alignment. The declared state order must survive timing."""
    marks = {b["id"]: b for b in timeline}
    last = timeline[-1]
    end = last["end"] + last.get("gap", 0) + last.get("hold", 0)
    events = []
    for event in spec["events"]:
        beat, marker = event["at"].split(".")
        at = cue_time(marks[beat], marker.lower(), strict=True) + event.get("offset", 0)
        start = at - event.get("send", {}).get("duration", 0)
        if start < -1e-7 or at >= end:
            raise ValueError("Event outside the film: " + event["at"])
        if events and at <= events[-1]["time"]:
            raise ValueError(
                "Events out of order. Combine simultaneous writes at " + event["at"]
            )
        events.append(
            dict(event, time=at, start=start, stop=at + event.get("span", 0.85))
        )
    return events


def window(fields, events, first, last):
    """Return committed values and only the effects overlapping this interval."""
    state = initial(fields)
    active = []
    for event in events:
        if event["time"] <= first:
            apply(state, event)
        if event["start"] <= last and event["stop"] >= first:
            active.append(event)
    return state, active


def message(s, event):
    packet = event["send"]
    points, color = packet["points"], event.get("color", C)
    dt = s.t - event["time"]
    x, y = points[-1]
    if dt < 0:
        p = smooth(1 + dt / packet["duration"])
        x, y = motion_path(points, p)
        w = min(148, max(76, len(packet["text"]) * 15 + 25))
        a = clamp((s.t - event["start"]) / 0.09)
        s.box(x - w / 2, y - 21, w, 42, color, 11, a=a)
        s.txt(x, y + 8, packet["text"], 24, BG, 1, w - 12, a)
        return
    p = dt / event.get("span", 0.85)
    if packet.get("lost"):
        a = clamp((1 - p) * 5)
        s.dot(x, y, 24, BG, a=a)
        for d in (-1, 1):
            s.line(x - 12, y - 12 * d, x + 12, y + 12 * d, R, 5, a)
        s.txt(x, y + 51, "Lost", 24, R, 1, a=a)
    else:
        s.dot(x, y, 10 + 24 * smooth(p), color, 3, 1 - p)


def draw(s, state, active):
    """Readouts stay anchored to the screen even while the drawing camera moves."""
    fields = s.plan["interactions"]["fields"]
    emphasis = {}
    for event in active:
        if s.t >= event["time"]:
            for name in (*event.get("focus", ()), *event.get("set", {})):
                emphasis[name] = event
    for name, field in fields.items():
        x, y = field["xy"]
        w = field["width"]
        left = x - w / 2
        value, color = state[name]
        s.box(left, y - 24, w, 48, P, 10)
        if name in emphasis:
            event = emphasis[name]
            k = (s.t - event["time"]) / event.get("span", 0.85)
            accent = event.get("color", C)
            s.box(left, y - 24, w, 48, None, 10, accent, 3, 1 - smooth(k))
            if event.get("meter") and event["focus"][0] == name:
                s.line(left + 6, y + 21, left + 6 + (w - 12) * k, y + 21, accent, 4)
        if "label" in field:
            s.txt(left + 12, y + 8, field["label"], 22, M, 1, w * 0.43 - 14, anchor=0)
            s.txt(left + w - 12, y + 9, value, 25, color, 1, w * 0.57 - 14, anchor=1)
        else:
            s.txt(x, y + 9, value, 26, color, 1, w - 14)
    for event in active:
        if "send" in event:
            message(s, event)
