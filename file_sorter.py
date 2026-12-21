from uuid import uuid4
from PIL import Image, ImageOps, UnidentifiedImageError
from collections.abc import Callable
import typing as tp
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
import argparse

VERY_TALL_ASPECT_RATIO = 2.0

class Orientation(Enum):
    VERY_TALL = auto()
    VERTICAL = auto()
    HORIZONTAL = auto()

@dataclass
class Picture:
    path : Path
    name : str | None
    dimensions : tp.Tuple[int, int]
    orientation : Orientation

def _default_naming_pattern(id: int) -> str:
    return f"Фото {id}"

def classify(width: int, height: int) -> Orientation:
    if width >= height:
        return Orientation.HORIZONTAL
    if height / width >= VERY_TALL_ASPECT_RATIO:
        return Orientation.VERY_TALL
    return Orientation.VERTICAL

def process_dir(
    base_dir : Path, 
    start_index : int = 1, 
    naming_pattern : Callable[[int], str] = _default_naming_pattern
) -> tp.List[Picture]:
    """
    Sorts pics in directory (very tall first, then vertical, then horizontal)
    Renames them according to a naming pattern ("Фото n.extension" by default)
    Handles exif rotations (apparently fpdf2 does not)
    """
    if not base_dir.exists():
        raise FileNotFoundError(f"No such directory: {base_dir}")
    elif not base_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {base_dir}")

    groups = {
        o: [] for o in (Orientation)
    }

    for pic_path in base_dir.iterdir():
        try:
            with Image.open(pic_path) as img:
                ImageOps.exif_transpose(img, in_place=True)
                orientation = classify(*img.size)
                swap_path = base_dir / f"{uuid4()}{pic_path.suffix}"
                pic = Picture(path=swap_path, dimensions=img.size, orientation=orientation, name=None)
                groups[orientation].append(pic)
                img.save(swap_path)
            pic_path.unlink()
        except UnidentifiedImageError: # thumbs.db
            pass

    ordered = sum([groups[i] for i in Orientation], start=[])

    for pos, pic in enumerate(ordered):
        path = pic.path
        new_name = naming_pattern(start_index + pos)
        pic.name = f"{base_dir.name}. {new_name}"
        pic.path = path.rename(path.with_stem(new_name))
    return ordered

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dir")
    args = parser.parse_args()
    print(process_dir(Path(args.dir)))

