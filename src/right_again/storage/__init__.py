"""Single-user evidence journal. Expensive replay runs outside the write lock."""

import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path

from right_again.core import CASES, VERSION

DDL = """
CREATE TABLE IF NOT EXISTS projects(
 id TEXT PRIMARY KEY, manifest TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS roots(
 path TEXT PRIMARY KEY, project TEXT REFERENCES projects ON DELETE CASCADE,
 setting TEXT NOT NULL CHECK(setting IN ('alpha','beta','unknown')));
CREATE TABLE IF NOT EXISTS journal(
 seq INTEGER PRIMARY KEY, project TEXT REFERENCES projects ON DELETE CASCADE,
 kind TEXT NOT NULL, scope TEXT NOT NULL, source TEXT NOT NULL, uid TEXT NOT NULL,
 payload TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP, version INTEGER DEFAULT 1,
 UNIQUE(project,uid));
CREATE INDEX IF NOT EXISTS by_scope ON journal(project,scope,kind,seq);
CREATE TABLE IF NOT EXISTS heads(
 project TEXT REFERENCES projects ON DELETE CASCADE, scope TEXT NOT NULL,
 revision INTEGER REFERENCES journal ON DELETE CASCADE, PRIMARY KEY(project,scope));
PRAGMA user_version=1;
"""


class Store:
    def __init__(self, root=None, home=None):
        self.root = str(Path(root or Path.cwd()).resolve(strict=True))
        self.home = Path(
            home or os.environ.get("RIGHT_AGAIN_HOME", Path.home() / ".right-again")
        ).resolve()
        if self.home.is_relative_to(Path(self.root)):
            raise ValueError("keep the evidence directory outside the bound root")
        self.path = self.home / "lessons.sqlite3"

    @contextmanager
    def db(self, write=False):
        if not self.path.exists():
            raise ValueError("run right-again bind first")
        conn = sqlite3.connect(
            self.path.as_uri() + ("?mode=rw" if write else "?mode=ro"), uri=True, timeout=1
        )
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys=ON")
            if conn.execute("PRAGMA user_version").fetchone()[0] != 1:
                raise ValueError("unknown database schema")
            if write:
                conn.execute("BEGIN IMMEDIATE")
            with conn:
                yield conn
        finally:
            conn.close()

    def bind(self, setting="alpha", link=None):
        self.home.mkdir(parents=True, exist_ok=True, mode=0o700)
        initial = sqlite3.connect(self.path)
        try:
            if initial.execute("PRAGMA user_version").fetchone()[0] not in (0, 1):
                raise ValueError("unknown schema")
            initial.executescript(DDL)
        finally:
            initial.close()
        with self.db(True) as db:
            existing = db.execute("SELECT project FROM roots WHERE path=?", (self.root,)).fetchone()
            if existing:
                if link and link != existing[0]:
                    raise ValueError("root already bound")
                db.execute("UPDATE roots SET setting=? WHERE path=?", (setting, self.root))
                return existing[0]
            project = link or uuid.uuid4().hex
            if not link:
                manifest = {"adapter": VERSION, "operations": [c.operation for c in CASES.values()]}
                db.execute(
                    "INSERT INTO projects(id,manifest) VALUES(?,?)", (project, json.dumps(manifest))
                )
            elif not db.execute("SELECT id FROM projects WHERE id=?", (link,)).fetchone():
                raise ValueError("unknown project")
            db.execute("INSERT INTO roots VALUES(?,?,?)", (self.root, project, setting))
            return project

    def binding(self, db=None):
        if db is None:
            with self.db() as conn:
                return self.binding(conn)
        row = db.execute("SELECT project,setting FROM roots WHERE path=?", (self.root,)).fetchone()
        if not row:
            raise ValueError("unbound project")
        return tuple(row)

    def purge(self):
        with self.db(True) as db:
            db.execute("DELETE FROM projects WHERE id=?", (self.binding(db)[0],))

    def history(self, kind=None, scope=None, limit=100):
        with self.db() as db:
            rows = db.execute(
                """SELECT seq,scope,kind,source,payload,created,uid FROM journal
             WHERE project=? AND (? IS NULL OR kind=?) AND (? IS NULL OR scope=?)
             ORDER BY seq DESC LIMIT ?""",
                (self.binding(db)[0], kind, kind, scope, scope, limit),
            )
            return [dict(dict(row), payload=json.loads(row["payload"])) for row in rows]

    def entry(self, uid, *, scope=None, kinds=None, source=None):
        """Resolve an ID only within the current project and expected request scope."""
        with self.db() as db:
            row = db.execute(
                "SELECT scope,kind,source,payload FROM journal WHERE project=? AND uid=?",
                (self.binding(db)[0], uid),
            ).fetchone()
            if not row:
                return None
            if (
                (scope is not None and row["scope"] != scope)
                or (kinds is not None and row["kind"] not in kinds)
                or (source is not None and row["source"] != source)
            ):
                raise ValueError(
                    "request ID already used for a different task, operation or client"
                )
            return dict(dict(row), payload=json.loads(row["payload"]))

    def lookup(self, uid, **filters):
        row = self.entry(uid, **filters)
        return row["payload"] if row else None

    def head(self, scope, db=None):
        if db is None:
            with self.db() as conn:
                return self.head(scope, conn)
        row = db.execute(
            """SELECT payload FROM journal j JOIN heads h ON h.revision=j.seq
            WHERE h.project=? AND h.scope=?""",
            (self.binding(db)[0], scope),
        ).fetchone()
        return json.loads(row[0]) if row else None

    def record(self, kind, scope, source, data, uid=None, expected=None):
        uid = uid or uuid.uuid4().hex
        with self.db(True) as db:
            project = self.binding(db)[0]
            row = db.execute(
                "SELECT kind,scope,source,payload FROM journal WHERE project=? AND uid=?",
                (project, uid),
            ).fetchone()
            if row:
                if tuple(row[:3]) != (kind, scope, source):
                    raise ValueError("request already used")
                return json.loads(row["payload"])
            payload = dict(data)
            if kind == "decision":
                current = self.head(scope, db)
                if self.binding(db)[1] != payload["setting"] or (
                    expected is not None and expected != (current["revision"] if current else 0)
                ):
                    raise ValueError("lesson or setting changed during recall, retry with a new ID")
            if kind == "lesson":
                previous = self.head(scope, db)
                before = previous["revision"] if previous else 0
                if expected != before:
                    raise ValueError("concurrent revision, refresh first")
                count = db.execute(
                    "SELECT COUNT(*) FROM journal WHERE project=? AND scope=? AND kind='lesson'",
                    (project, scope),
                ).fetchone()[0]
                payload.update(revision=count + 1, predecessor=before or None, source=source)
            seq = db.execute(
                """INSERT INTO journal(project,kind,scope,source,uid,payload)
               VALUES(?,?,?,?,?,?)""",
                (project, kind, scope, source, uid, json.dumps(payload)),
            ).lastrowid
            if kind == "lesson" and (
                payload["status"] != "pending" or not previous or previous["status"] == "pending"
            ):
                db.execute("INSERT OR REPLACE INTO heads VALUES(?,?,?)", (project, scope, seq))
            return payload
