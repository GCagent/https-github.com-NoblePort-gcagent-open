"""Private, atomically replaced Google authorized-user JSON."""
import os
import tempfile
from pathlib import Path


def load_token(path, reader):
    path = Path(path)
    if path.suffix != '.json' or not path.exists():
        return None
    return reader(str(path))


def save_token(path, credentials):
    path = Path(path)
    if path.suffix != '.json':
        raise ValueError("Choose a JSON file for the OAuth cache.")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Same directory keeps the atomic rename on one filesystem.
    with tempfile.NamedTemporaryFile(
        mode='w', encoding='utf-8', dir=path.parent, prefix='.oauth-', delete=False
    ) as temp:
        try:
            temp.write(credentials.to_json())
            temp.flush()
            os.fsync(temp.fileno())
        except BaseException:
            temp.close()
            Path(temp.name).unlink(missing_ok=True)
            raise
    try:
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)
