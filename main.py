import asyncio
import logging
import argparse
from pathlib import Path

import aiopath
import aioshutil


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Async file sorter: distributes files into subfolders by extension."
    )
    parser.add_argument(
        "source",
        type=str,
        help="Path to the source folder to read files from.",
    )
    parser.add_argument(
        "output",
        type=str,
        help="Path to the output folder where sorted files will be placed.",
    )
    args = parser.parse_args()

    source = Path(args.source)
    if not source.exists():
        parser.error(f"Source folder does not exist: {source}")
    if not source.is_dir():
        parser.error(f"Source path is not a directory: {source}")

    return args


async def copy_file(
    file: aiopath.AsyncPath,
    output: aiopath.AsyncPath,
    stats: dict,
) -> None:
    try:
        suffix = file.suffix.lower()
        folder_name = suffix.lstrip(".") if suffix else "no_extension"
        dest_dir = output / folder_name
        await dest_dir.mkdir(parents=True, exist_ok=True)
        dest_file = dest_dir / file.name
        await aioshutil.copy2(file, dest_file)
        stats["copied"] += 1
        stats["folders"].add(folder_name)
    except Exception as e:
        logger.error("Failed to copy file %s: %s", file, e)
        stats["errors"] += 1


async def read_folder(
    source: aiopath.AsyncPath,
    output: aiopath.AsyncPath,
    stats: dict,
) -> None:
    tasks = []
    try:
        async for entry in source.iterdir():
            if await entry.is_dir():
                tasks.append(asyncio.create_task(read_folder(entry, output, stats)))
            elif await entry.is_file():
                tasks.append(asyncio.create_task(copy_file(entry, output, stats)))
    except Exception as e:
        logger.error("Failed to read folder %s: %s", source, e)

    if tasks:
        await asyncio.gather(*tasks)


async def main() -> None:
    args = parse_args()
    source = aiopath.AsyncPath(args.source)
    output = aiopath.AsyncPath(args.output)

    logger.info("Starting file sorter")
    logger.info("Source : %s", args.source)
    logger.info("Output : %s", args.output)

    stats = {"copied": 0, "errors": 0, "folders": set()}
    await output.mkdir(parents=True, exist_ok=True)
    await read_folder(source, output, stats)

    logger.info("Done. Copied: %d files | Folders created: %d | Errors: %d",
                stats["copied"], len(stats["folders"]), stats["errors"])


if __name__ == "__main__":
    asyncio.run(main())
