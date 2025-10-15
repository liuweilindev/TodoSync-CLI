import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict


DATA_DIR = Path.home() / ".todsync"
LOCAL_FILE = DATA_DIR / "todos.json"
REMOTE_SNAPSHOT = DATA_DIR / "remote.json"


def _ensure_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class Todo:
    id: int
    text: str
    done: bool = False


class TodoStore:
    def __init__(self, path: Path):
        self.path = path
        _ensure_dir()
        if not self.path.exists():
            self._write([])

    @classmethod
    def default(cls) -> "TodoStore":
        return cls(LOCAL_FILE)

    def _read(self) -> List[Dict]:
        try:
            return json.loads(self.path.read_text())
        except FileNotFoundError:
            return []

    def _write(self, items: List[Dict]) -> None:
        self.path.write_text(json.dumps(items, indent=2))

    def list(self) -> List[Dict]:
        return self._read()

    def _next_id(self) -> int:
        items = self._read()
        return (max([i["id"] for i in items]) + 1) if items else 1

    def add(self, text: str) -> int:
        items = self._read()
        tid = self._next_id()
        items.append(asdict(Todo(id=tid, text=text)))
        self._write(items)
        return tid

    def done(self, tid: int) -> bool:
        items = self._read()
        hit = False
        for it in items:
            if it["id"] == tid:
                it["done"] = True
                hit = True
                break
        if hit:
            self._write(items)
        return hit

    def remove(self, tid: int) -> bool:
        items = self._read()
        new = [i for i in items if i["id"] != tid]
        if len(new) != len(items):
            self._write(new)
            return True
        return False


class Syncer:
    def __init__(self, local: Path, remote: Path):
        self.local = local
        self.remote = remote
        _ensure_dir()
        if not self.remote.exists():
            self.remote.write_text("[]")

    @classmethod
    def default(cls) -> "Syncer":
        return cls(LOCAL_FILE, REMOTE_SNAPSHOT)

    def push(self) -> None:
        # overwrite remote with local for simplicity
        data = LOCAL_FILE.read_text() if LOCAL_FILE.exists() else "[]"
        self.remote.write_text(data)

    def pull(self) -> None:
        # naive merge: union by id, prefer remote state
        local = json.loads(self.local.read_text()) if self.local.exists() else []
        remote = json.loads(self.remote.read_text()) if self.remote.exists() else []
        by_id: Dict[int, Dict] = {it["id"]: it for it in local}
        for it in remote:
            by_id[it["id"]] = it
        merged = sorted(by_id.values(), key=lambda x: x["id"])  # stable order
        self.local.write_text(json.dumps(merged, indent=2))
