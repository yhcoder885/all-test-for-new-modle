"""Reconstruct the source-frame mapping for the 60 fps Lamplight cut."""
import csv
import sys

SHOTS = (("rain", 0, 990), ("meadow", 942, 840), ("snow", 1734, 708))
LENGTH = max(start + count for _, start, count in SHOTS)


def mapping(frame):
    if not 0 <= frame < LENGTH:
        raise ValueError("frame outside cut")
    active = [(name, start, count) for name, start, count in SHOTS
              if start <= frame < start + count]
    if len(active) == 1:
        name, start, _ = active[0]
        return {name: (frame - start, 256)}
    (left, first, count), (right, second, _) = active
    overlap = first + count - second
    t = (frame - second + 0.5) / overlap
    weight = int(256 * t * t * (3 - 2 * t) + 0.5)
    return {left: (frame - first, 256 - weight), right: (frame - second, weight)}


def export(stream):
    writer = csv.writer(stream)
    fields = [name + suffix for name, _, _ in SHOTS
              for suffix in ("_frame", "_weight")]
    writer.writerow(["frame", *fields])
    for frame in range(LENGTH):
        values = mapping(frame)
        writer.writerow([frame, *(v for name, _, _ in SHOTS
                                  for v in values.get(name, ("", "")))])


if __name__ == "__main__":
    export(sys.stdout)
