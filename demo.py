from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    path = Path("demo.zip")
    with ZipFile(path, "x", ZIP_DEFLATED) as archive:
        archive.writestr("index.html", "<!doctype html><title>Demo</title>")
        archive.writestr("assets/style.css", "body { color: #222; }\n")
    print(path)


if __name__ == "__main__":
    main()
