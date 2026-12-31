"""Reproduce a failure and verify a fix. No external services or persistent data."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from queue import Empty, Queue
import sqlite3
from threading import Barrier, Lock


def pool():
    idle = Queue()
    with closing(sqlite3.connect(":memory:")) as db:
        idle.put(db)

        def handle(release):
            connection = idle.get_nowait()
            try:
                connection.execute("select * from missing_table")
            except sqlite3.OperationalError:
                return
            finally:
                if release:
                    idle.put(connection)

        handle(False)
        try:
            idle.get_nowait()
        except Empty:
            pass
        else:
            raise AssertionError("leak not reproduced")
        # Reset the fixture. Never force-return another request's connection.
        idle.put(db)
        handle(True)
        result = idle.qsize()
        idle.get_nowait().execute("select 1").fetchone()
        return "available connections", 0, result, (0, 1)


def stampede():
    def run(coalesce):
        cache = {}
        origin = []
        gate = Barrier(8, timeout=10)
        lock = Lock()

        def get(_):
            # All eight readers miss before any fill can start.
            if "sku" not in cache:
                gate.wait()
                with lock:
                    if not coalesce or "sku" not in cache:
                        origin.append(1)
                        cache["sku"] = 42
            return cache["sku"]

        with ThreadPoolExecutor(max_workers=8) as executor:
            results = list(executor.map(get, range(8)))
            assert results == [42] * 8
        return len(origin)
    return "origin reads", run(False), run(True), (8, 1)


def payment():
    def run(dedupe):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("create table receipts (id text primary key, amount int)")
            db.execute("create table ledger (amount int)")
            def apply(key, amount):
                with db:
                    if dedupe:
                        row = db.execute("select amount from receipts where id=?", (key,)).fetchone()
                        if row:
                            return "replay" if row[0] == amount else "conflict"
                        db.execute("insert into receipts values (?, ?)", (key, amount))
                    db.execute("insert into ledger values (?)", (amount,))
                    return "accepted"
            # The first reply is lost after commit.
            first = apply("order-7", 100)
            second = apply("order-7", 100)
            assert first == "accepted"
            if dedupe:
                assert second == "replay" and apply("order-7", 200) == "conflict"
            return db.execute("select sum(amount) from ledger").fetchone()[0]
    return "debited units", run(False), run(True), (200, 100)


def deadlock():
    a, b = Lock(), Lock()
    gate = Barrier(2, timeout=10)

    def probe(locks):
        first, second = locks
        with first:
            gate.wait()
            blocked = not second.acquire(False)
            if not blocked:
                second.release()
            gate.wait()
            return int(blocked)

    def ordered(_):
        with a, b:
            return 1

    with ThreadPoolExecutor(max_workers=2) as workers:
        blocked = sum(workers.map(probe, [(a, b), (b, a)]))
        completed = sum(workers.map(ordered, range(2)))
    assert completed == 2
    return "circular wait edges", blocked, 0, (2, 0)


def retry():
    def calls(budget):
        attempts = []
        def fetch(depth):
            for _ in range(3 if depth in budget else 1):
                if depth == 2:
                    attempts.append("timeout")
                elif fetch(depth + 1):
                    return True
            return False
        fetch(0)
        return len(attempts)
    return "origin attempts", calls({0, 1, 2}), calls({0}), (27, 3)


def replica():
    with closing(sqlite3.connect(":memory:")) as primary, closing(sqlite3.connect(":memory:")) as follower:
        primary.execute("create table profile (version int)")
        primary.execute("insert into profile values (1)")
        primary.commit()
        primary.backup(follower)
        primary.execute("update profile set version=2")
        primary.commit()
        def version(db):
            return db.execute("select version from profile").fetchone()[0]
        stale = version(follower)
        observed = version(primary if stale < 2 else follower)
        primary.backup(follower)
        assert version(follower) == observed
        return "observed version", stale, observed, (1, 2)


LABS = {fn.__name__: fn for fn in (pool, stampede, payment, deadlock, retry, replica)}
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=["all", *LABS], nargs="?", default="all")
    parser.add_argument("--lang", choices=["vi", "en"], default="vi")
    args = parser.parse_args()
    labels = ["Kết nối rảnh", "Lượt đọc nguồn", "Đơn vị bị trừ", "Cạnh chờ vòng", "Lượt gọi nguồn", "Phiên bản đọc"]
    for i, (name, fn) in enumerate(LABS.items()):
        if args.name not in ("all", name):
            continue
        label, before, after, expected = fn()
        if (before, after) != expected:
            raise AssertionError((name, before, after, expected))
        print(f"{name} | {labels[i] if args.lang == 'vi' else label} | {before} -> {after}")
