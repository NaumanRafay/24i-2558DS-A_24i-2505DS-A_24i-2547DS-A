import hashlib
from pathlib import Path


def source_hash():
    digest = hashlib.sha256()
    for folder in ["generator", "validator"]:
        for path in sorted(Path(folder).rglob("*.py")):
            digest.update(path.as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()
