import asyncio
import argparse
import logging
from pathlib import Path
import shutil
import aiofiles.os

\
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Парсер 
parser = argparse.ArgumentParser(description="Асинхронне сортування файлів")
parser.add_argument("source", help="PATH 1 - input")
parser.add_argument("output", help="PATH 2 -output")
args = parser.parse_args()

source_path = Path(args.source).resolve()
output_path = Path(args.output).resolve()

async def copy_file(file_path: Path):
    try:
        ext = file_path.suffix[1:].lower() or "no_extension"
        target_dir = output_path / ext
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / file_path.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_file)
        logging.info(f"Copied: {file_path} → {target_file}")
    except Exception as e:
        logging.error(f"Copy error {file_path}: {e}")

async def read_folder(folder_path: Path):
    tasks = []
    async for entry in aiofiles.os.scandir(folder_path):
        path = Path(folder_path) / entry.name
        if entry.is_dir():
            tasks.append(read_folder(path))
        elif entry.is_file():
            tasks.append(copy_file(path))
    await asyncio.gather(*tasks)

async def main():
    if not source_path.exists() or not source_path.is_dir():
        logging.error(f"Wrong path {source_path}")
        return
    output_path.mkdir(parents=True, exist_ok=True)
    await read_folder(source_path)

if __name__ == "__main__":
    asyncio.run(main())
