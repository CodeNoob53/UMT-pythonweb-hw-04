# Async File Sorter

Asynchronous Python script that reads files from a source folder and distributes them into subfolders in the output folder based on file extensions.

## Requirements

```bash
pip install aiopath aioshutil
```

## Usage

```bash
python main.py <source> <output>
```

**Arguments:**
- `source` — path to the folder with files to sort
- `output` — path to the folder where sorted files will be placed

## Example

```bash
python main.py ./downloads ./sorted
```

Input structure:
```
downloads/
├── photo.png
├── report.pdf
├── docs/
│   └── notes.txt
└── script.py
```

Output structure:
```
sorted/
├── png/
│   └── photo.png
├── pdf/
│   └── report.pdf
├── txt/
│   └── notes.txt
└── py/
│   └── script.py
```

Files without an extension are placed in the `no_extension` subfolder.

## How It Works

- `read_folder` — recursively traverses the source folder; each file and subdirectory is processed as a separate async task via `asyncio.gather`
- `copy_file` — copies (does not move) the file to `output/<extension>/` based on its suffix; creates the target subdirectory if it does not exist
- Errors are caught and logged via the `logging` module without interrupting execution
