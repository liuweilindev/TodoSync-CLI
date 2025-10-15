import argparse
from .core import TodoStore, Syncer


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="todsync", description="TodoSync CLI")
    sub = p.add_subparsers(dest="cmd")

    addp = sub.add_parser("add", help="Add a todo")
    addp.add_argument("text", help="Todo text")

    listp = sub.add_parser("list", help="List todos")

    donep = sub.add_parser("done", help="Mark a todo done by id")
    donep.add_argument("id", type=int)

    rmp = sub.add_parser("rm", help="Remove a todo by id")
    rmp.add_argument("id", type=int)

    syncp = sub.add_parser("sync", help="Simulate sync with remote snapshot")
    syncp.add_argument("--pull", action="store_true", help="pull remote into local")
    syncp.add_argument("--push", action="store_true", help="push local into remote")

    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = TodoStore.default()

    if args.cmd == "add":
        tid = store.add(args.text)
        print(f"added {tid}: {args.text}")
        return 0
    if args.cmd == "list":
        for t in store.list():
            flag = "[x]" if t["done"] else "[ ]"
            print(f"{t['id']:3d} {flag} {t['text']}")
        return 0
    if args.cmd == "done":
        ok = store.done(args.id)
        print("ok" if ok else "not found")
        return 0 if ok else 1
    if args.cmd == "rm":
        ok = store.remove(args.id)
        print("removed" if ok else "not found")
        return 0 if ok else 1
    if args.cmd == "sync":
        syncer = Syncer.default()
        if args.pull:
            syncer.pull()
            print("pulled")
        if args.push:
            syncer.push()
            print("pushed")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
