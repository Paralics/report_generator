from file_sorter import process_dir
from pdfgen import DefaultReportGen
from pathlib import Path
from collections.abc import Callable
import argparse

def main(
    dir : Path,
    output="picture.pdf",
    heading=None,
    subheading=None,
    progress : Callable[[int, int], None] | None = None
):
    gen = DefaultReportGen(dir / output)
    start_index = 1
    dirs = []
    for file in dir.iterdir():
        if file.is_dir():
            dirs.append(file)
    dirs.sort()
    total = len(dirs)
    if progress is not None:
        progress(0, total)
    done = 0
    for subdir in dirs:
        pics = process_dir(subdir, start_index=start_index)
        start_index += len(pics)
        gen.render(pics, heading=heading, subheading=subheading)
        done += 1
        if progress is not None:
            progress(done, total)
    gen.pdf.output(output)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dir")    
    heading="Общество с ограниченной ответственностью «ПоморКом»" 
    subheading="163016, г. Архангельск, ул. Октябрьская, д.3, стр. 7, каб.1"
    args = parser.parse_args()
    main(Path(args.dir), "pictures.pdf", heading, subheading)
