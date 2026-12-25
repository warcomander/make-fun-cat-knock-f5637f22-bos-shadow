"""The Cat Clearly Did Not Knock Over That Mug.

One square picture: a tabby house cat sits upright and perfectly
calm on a sunlit kitchen counter, deadpan innocent stare straight
at the viewer, both front paws planted neatly in plain sight.
Beside her a coffee mug lies freshly toppled, coffee still
splashing mid-air and pooling on the wood. She clearly never
touched it -- except her own shadow on the wall behind her shows
a cat's paw stretched out toward the mug, caught mid-swipe. The
shadow is the second beat and the whole joke: the cat's face
pleads innocent while her shadow confesses.

The picture ships beside this program as entry.jpg (1024 by
1024). This program writes those exact bytes to
/output/entry.png, deterministically, every run.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MAX_BYTES = 1_048_576


def picture_path() -> str:
    """The shipped picture sits beside this program in the repo."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.jpg")


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    pos = 2  # past the SOI marker
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("entry.jpg has a malformed JPEG segment")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        seg_len = int.from_bytes(data[pos + 2 : pos + 4], "big")
        if seg_len < 2:
            raise ValueError("entry.jpg has a malformed JPEG segment")
        pos += 2 + seg_len
    raise ValueError("entry.jpg has no JPEG frame segment")


def check_picture(path: str) -> bytes:
    """Hold the picture to the gate: whole 1024x1024 JPEG, at most 1 MiB."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 4:
        raise ValueError("entry.jpg is too short to be a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg is {len(data)} bytes, over 1 MiB")
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("entry.jpg does not start with a JPEG header")
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("entry.jpg does not end with a JPEG trailer")
    if jpeg_size(data) != (1024, 1024):
        raise ValueError("entry.jpg is not the square 1024x1024 picture")
    return data


def describe_scene() -> str:
    """Name the gag in one breath, for anyone reading the source.

    A calm tabby, a toppled mug, coffee splashing and pooling, a
    deadpan innocent stare -- and on the wall, the cat's own
    shadow reaching a paw toward the mug. Innocence, contradicted
    by her shadow.
    """
    beats = (
        "calm tabby on the counter",
        "freshly knocked-over mug",
        "coffee splashing and pooling",
        "deadpan innocent stare",
        "both paws planted in plain sight",
        "shadow paw caught mid-swipe",
    )
    return " + ".join(beats)


def main() -> None:
    _scene = describe_scene()
    if "shadow paw caught mid-swipe" not in _scene:
        raise ValueError("the confessing shadow is the whole joke")
    if "deadpan innocent stare" not in _scene:
        raise ValueError("the innocent face must contradict the shadow")
    data = check_picture(picture_path())
    folder = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
