"""Check localized changes using the already decoded RGB frames."""

from collections import defaultdict
from math import ceil

import numpy as np

from .interactions import apply, initial, schedule


class FieldAudit:
    """Check the interior of a readout immediately before and after each write."""

    def __init__(self, plan, timeline):
        self.pending = defaultdict(list)
        self.results = []
        self.aspect = plan.get("aspect", "9:16")
        if "interactions" not in plan:
            return
        spec = plan["interactions"]
        fields = spec["fields"]
        state = initial(fields)
        for event in schedule(spec, timeline):
            for name, value in event.get("set", {}).items():
                old = state[name][0]
                if old == value:
                    continue
                item = {
                    "at": event["at"],
                    "seconds": event["time"],
                    "field": name,
                    "before": old,
                    "after": value,
                    "changed_pixels": None,
                }
                self.results.append(item)
                self.pending[event["time"]].append((fields[name], item))
            apply(state, event)

    def prepare(self, fps):
        self.frames = defaultdict(list)
        for at, entries in self.pending.items():
            self.frames[ceil(at * fps)].extend(entries)

    def observe(self, i, previous, rgb):
        if previous is None or i not in self.frames:
            return
        h, w = rgb.shape[:2]
        scale = w / 720 if self.aspect == "9:16" else h / 1060
        for field, item in self.frames[i]:
            x, y = field["xy"]
            x = (x - 360) * scale + w / 2
            y = (y - 640) * scale + h / 2
            half = field["width"] * scale / 2
            left = x - half * (0.12 if "label" in field else 1)
            region = np.s_[
                round(y - 15 * scale) : round(y + 15 * scale),
                round(left + 4 * scale) : round(x + half - 4 * scale),
            ]
            diff = np.abs(rgb[region].astype("int16") - previous[region])
            item["changed_pixels"] = int((np.max(diff, axis=2) > 12).sum())

    def missing(self):
        return [r for r in self.results if (r["changed_pixels"] or 0) < 3]
