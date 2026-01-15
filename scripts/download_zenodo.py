from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable
from urllib.request import urlopen


def fetch_json(url: str) -> dict:
    with urlopen(url) as response:
        return json.loads(response.read().decode("utf-8"))


def resolve_record(doi: str) -> dict:
    query_url = f"https://zenodo.org/api/records/?q=doi:{doi}"
    data = fetch_json(query_url)
    hits = data.get("hits", {}).get("hits", [])
    if not hits:
        raise ValueError(f"No Zenodo record found for DOI {doi}")
    return hits[0]


def stream_download(url: str, destination: Path, chunk_size: int = 1024 * 1024) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(url) as response, destination.open("wb") as handle:
        downloaded = 0
        while True:
            chunk = response.read(chunk_size)
            if not chunk:
                break
            handle.write(chunk)
            downloaded += len(chunk)
            print(f"Downloaded {downloaded / (1024 * 1024):.1f} MB", end="\r")
    print(f"Downloaded to {destination}")


def download_files(
    record: dict, output_dir: Path, targets: Iterable[str] | None
) -> None:
    files = record.get("files", [])
    if not files:
        raise ValueError("No files found in Zenodo record.")
    for file_meta in files:
        filename = file_meta.get("key")
        if not filename:
            continue
        if targets and filename not in targets:
            continue
        download_url = file_meta.get("links", {}).get("download")
        if not download_url:
            raise ValueError(f"Missing download link for {filename}")
        destination = output_dir / filename
        if destination.exists():
            print(f"Skipping existing file {destination}")
            continue
        print(f"Downloading {filename}...")
        stream_download(download_url, destination)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download BOLD-GPCRs assets from Zenodo."
    )
    parser.add_argument(
        "--doi",
        default="10.5281/zenodo.16740418",
        help="Zenodo DOI to download from.",
    )
    parser.add_argument(
        "--output-dir",
        default="data/zenodo",
        help="Directory to store downloaded files.",
    )
    parser.add_argument(
        "--file",
        action="append",
        dest="files",
        default=[],
        help="Specific filename to download (repeatable).",
    )
    args = parser.parse_args()

    try:
        record = resolve_record(args.doi)
        targets = args.files or None
        download_files(record, Path(args.output_dir), targets)
    except Exception as exc:
        print(f"Download failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
