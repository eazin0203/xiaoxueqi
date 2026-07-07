from __future__ import annotations

import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SNAPSHOT_DIR = DATA_DIR / "snapshots"
DB_PATH = DATA_DIR / "smart_home.db"
HOST = os.environ.get("SMART_HOME_HOST", "127.0.0.1")
PORT = int(os.environ.get("SMART_HOME_PORT", "8000"))


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def db() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row else None


def bool_value(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        return value.lower() in {"1", "true", "yes", "on", "open", "开"}
    return False


def init_db() -> None:
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS authorized_people (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                role TEXT NOT NULL,
                access_level TEXT NOT NULL DEFAULT '授权',
                face_image_path TEXT,
                last_access_at TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS device_status (
                device_name TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                numeric_value REAL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sensor_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                temperature REAL NOT NULL,
                brightness INTEGER NOT NULL,
                door_open INTEGER NOT NULL,
                window_open INTEGER NOT NULL,
                balcony_open INTEGER NOT NULL,
                fan_on INTEGER NOT NULL,
                ac_on INTEGER NOT NULL,
                recorded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS camera_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                captured_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS recognition_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                snapshot_id INTEGER,
                recognition_type TEXT NOT NULL,
                target_name TEXT,
                allowed INTEGER,
                confidence REAL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (snapshot_id) REFERENCES camera_snapshots(id)
            );

            CREATE TABLE IF NOT EXISTS access_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT NOT NULL,
                allowed INTEGER NOT NULL,
                method TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        seed_if_empty(conn)


def seed_if_empty(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM authorized_people").fetchone()[0]
    if count:
        return

    stamp = now_iso()
    people = [
        ("李同学", "组员", "授权", "faces/li.jpg", "2026-07-06T10:08:00"),
        ("王同学", "组员", "授权", "faces/wang.jpg", "2026-07-06T09:42:00"),
        ("陌生人", "访客", "拒绝", None, None),
    ]
    conn.executemany(
        """
        INSERT INTO authorized_people
        (name, role, access_level, face_image_path, last_access_at, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [(name, role, access, face, last, stamp) for name, role, access, face, last in people],
    )

    devices = [
        ("temperature", "normal", 28.4),
        ("threshold", "set", 30),
        ("fan", "off", 0),
        ("door", "locked", 0),
        ("light", "on", 62),
        ("ac", "off", 0),
        ("window", "open", 1),
        ("balcony", "closed", 0),
    ]
    conn.executemany(
        """
        INSERT INTO device_status (device_name, status, numeric_value, updated_at)
        VALUES (?, ?, ?, ?)
        """,
        [(device, status, value, stamp) for device, status, value in devices],
    )

    start = datetime(2026, 7, 6, 8, 0, 0)
    rows = [
        (26.8, 48, 0, 0, 0, 0, 0),
        (27.2, 55, 0, 1, 0, 0, 0),
        (28.4, 62, 0, 1, 0, 0, 0),
        (29.1, 66, 0, 1, 0, 0, 0),
        (30.3, 72, 0, 0, 0, 1, 0),
        (31.0, 70, 0, 0, 0, 1, 1),
        (29.7, 58, 1, 0, 0, 0, 1),
        (28.9, 54, 0, 0, 0, 0, 0),
        (28.1, 60, 0, 1, 0, 0, 0),
        (27.5, 65, 0, 1, 0, 0, 0),
        (27.0, 72, 0, 0, 0, 0, 0),
        (26.6, 80, 0, 0, 0, 0, 0),
    ]
    conn.executemany(
        """
        INSERT INTO sensor_history
        (temperature, brightness, door_open, window_open, balcony_open, fan_on, ac_on, recorded_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (*row, (start + timedelta(hours=index)).isoformat(timespec="seconds"))
            for index, row in enumerate(rows)
        ],
    )

    conn.execute(
        """
        INSERT INTO access_logs (person_name, allowed, method, message, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("系统", 1, "system", "系统启动，等待门禁识别。", stamp),
    )


def get_device_map(conn: sqlite3.Connection) -> dict:
    rows = conn.execute("SELECT * FROM device_status").fetchall()
    return {row["device_name"]: row for row in rows}


def set_device(conn: sqlite3.Connection, device: str, status: str, numeric_value: float | None = None) -> None:
    conn.execute(
        """
        INSERT INTO device_status (device_name, status, numeric_value, updated_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(device_name) DO UPDATE SET
            status = excluded.status,
            numeric_value = excluded.numeric_value,
            updated_at = excluded.updated_at
        """,
        (device, status, numeric_value, now_iso()),
    )


def latest_snapshot(conn: sqlite3.Connection) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM camera_snapshots ORDER BY id DESC LIMIT 1").fetchone()


def latest_object_detection(conn: sqlite3.Connection) -> list[dict]:
    row = conn.execute(
        """
        SELECT result_json FROM recognition_results
        WHERE recognition_type = 'object'
        ORDER BY id DESC LIMIT 1
        """
    ).fetchone()
    if not row:
        return [{"label": "person", "confidence": 0.94}, {"label": "lamp", "confidence": 0.87}]
    return json.loads(row["result_json"]).get("detections", [])


def latest_face_result(conn: sqlite3.Connection) -> str:
    row = conn.execute(
        """
        SELECT target_name, allowed FROM recognition_results
        WHERE recognition_type = 'face'
        ORDER BY id DESC LIMIT 1
        """
    ).fetchone()
    if not row:
        return "等待识别"
    prefix = "授权人员" if row["allowed"] else "非授权人员"
    return f"{prefix}：{row['target_name']}"


def latest_access_text(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT message FROM access_logs ORDER BY id DESC LIMIT 1").fetchone()
    return row["message"] if row else "等待识别"


def dashboard_payload(conn: sqlite3.Connection) -> dict:
    devices = get_device_map(conn)
    snapshot = latest_snapshot(conn)
    temperature = float(devices["temperature"]["numeric_value"])
    threshold = float(devices["threshold"]["numeric_value"])
    return {
        "temperature": temperature,
        "threshold": threshold,
        "fanOn": devices["fan"]["status"] == "on",
        "doorOpen": devices["door"]["status"] == "open",
        "brightness": int(devices["light"]["numeric_value"] or 0),
        "lightOn": devices["light"]["status"] == "on",
        "acOn": devices["ac"]["status"] == "on",
        "windowOpen": devices["window"]["status"] == "open",
        "balconyOpen": devices["balcony"]["status"] == "open",
        "camera": {
            "fileName": snapshot["file_name"] if snapshot else "camera_20260706_1008.jpg",
            "status": "监控中",
            "faceResult": latest_face_result(conn),
            "detections": latest_object_detection(conn),
        },
        "lastAccess": latest_access_text(conn),
    }


def history_payload(conn: sqlite3.Connection, hours: int) -> list[dict]:
    rows = conn.execute(
        """
        SELECT * FROM sensor_history
        ORDER BY recorded_at DESC
        LIMIT ?
        """,
        (hours,),
    ).fetchall()
    rows = list(reversed(rows))
    return [
        {
            "time": datetime.fromisoformat(row["recorded_at"]).strftime("%H:%M"),
            "temperature": row["temperature"],
            "brightness": row["brightness"],
            "door": "开" if row["door_open"] else "关",
            "window": "开" if row["window_open"] else "关",
        }
        for row in rows
    ]


def people_payload(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM authorized_people ORDER BY id").fetchall()
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "role": row["role"],
            "access": row["access_level"],
            "last": datetime.fromisoformat(row["last_access_at"]).strftime("%H:%M")
            if row["last_access_at"]
            else "无记录",
        }
        for row in rows
    ]


def record_history_from_devices(conn: sqlite3.Connection) -> None:
    payload = dashboard_payload(conn)
    conn.execute(
        """
        INSERT INTO sensor_history
        (temperature, brightness, door_open, window_open, balcony_open, fan_on, ac_on, recorded_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload["temperature"],
            payload["brightness"],
            int(payload["doorOpen"]),
            int(payload["windowOpen"]),
            int(payload["balconyOpen"]),
            int(payload["fanOn"]),
            int(payload["acOn"]),
            now_iso(),
        ),
    )


def capture_snapshot(conn: sqlite3.Connection) -> dict:
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    file_name = f"camera_{stamp}.jpg"
    file_path = SNAPSHOT_DIR / file_name
    file_path.write_text("placeholder snapshot file for integration testing\n", encoding="utf-8")
    cursor = conn.execute(
        "INSERT INTO camera_snapshots (file_name, file_path, captured_at) VALUES (?, ?, ?)",
        (file_name, str(file_path), now_iso()),
    )

    detections = [{"label": "person", "confidence": 0.94}, {"label": "lamp", "confidence": 0.87}]
    result = {"detections": detections}
    conn.execute(
        """
        INSERT INTO recognition_results
        (snapshot_id, recognition_type, target_name, allowed, confidence, result_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (cursor.lastrowid, "object", None, None, 0.94, json.dumps(result, ensure_ascii=False), now_iso()),
    )
    return {"fileName": file_name, "detections": detections}


def recognize_face(conn: sqlite3.Connection, name: str) -> dict:
    person = conn.execute("SELECT * FROM authorized_people WHERE name = ?", (name,)).fetchone()
    allowed = bool(person and person["access_level"] == "授权")
    confidence = 0.92 if allowed else 0.41
    message = f"{name} 已通过" if allowed else f"{name} 被拒绝"

    if person:
        conn.execute(
            "UPDATE authorized_people SET last_access_at = ? WHERE id = ?",
            (now_iso(), person["id"]),
        )
    if allowed:
        set_device(conn, "door", "open", 1)

    conn.execute(
        """
        INSERT INTO recognition_results
        (snapshot_id, recognition_type, target_name, allowed, confidence, result_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            None,
            "face",
            name,
            int(allowed),
            confidence,
            json.dumps({"name": name, "allowed": allowed, "confidence": confidence}, ensure_ascii=False),
            now_iso(),
        ),
    )
    conn.execute(
        """
        INSERT INTO access_logs (person_name, allowed, method, message, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (name, int(allowed), "face", message, now_iso()),
    )
    return {"name": name, "allowed": allowed, "confidence": confidence}


class SmartHomeHandler(BaseHTTPRequestHandler):
    server_version = "SmartHomeBackend/1.0"

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s - %s\n" % (self.log_date_time_string(), fmt % args))

    def send_json(self, data, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if not length:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.removeprefix("/api")
        query = parse_qs(parsed.query)
        try:
            with db() as conn:
                if path == "/health":
                    self.send_json({"ok": True, "time": now_iso()})
                elif path == "/dashboard":
                    self.send_json(dashboard_payload(conn))
                elif path == "/authorized-people":
                    self.send_json(people_payload(conn))
                elif path == "/history":
                    hours = int(query.get("hours", ["12"])[0])
                    self.send_json(history_payload(conn, hours))
                elif path == "/access/logs":
                    rows = conn.execute("SELECT * FROM access_logs ORDER BY id DESC LIMIT 30").fetchall()
                    self.send_json([dict(row) for row in rows])
                else:
                    self.send_json({"error": f"Unknown path: {path}"}, 404)
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.removeprefix("/api")
        try:
            payload = self.read_json()
            with db() as conn:
                if path == "/camera/snapshot":
                    self.send_json(capture_snapshot(conn))
                elif path == "/access/face-recognition":
                    name = payload.get("name", "陌生人")
                    self.send_json(recognize_face(conn, name))
                elif path == "/hardware/telemetry":
                    self.update_from_telemetry(conn, payload)
                    record_history_from_devices(conn)
                    self.send_json(dashboard_payload(conn))
                else:
                    self.send_json({"error": f"Unknown path: {path}"}, 404)
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)

    def do_PATCH(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.removeprefix("/api")
        try:
            payload = self.read_json()
            with db() as conn:
                if path.startswith("/devices/"):
                    device = path.rsplit("/", 1)[-1]
                    self.update_device(conn, device, payload)
                    record_history_from_devices(conn)
                    self.send_json({"ok": True, "device": device, **payload})
                else:
                    self.send_json({"error": f"Unknown path: {path}"}, 404)
        except Exception as exc:
            self.send_json({"error": str(exc)}, 500)

    def update_device(self, conn: sqlite3.Connection, device: str, payload: dict) -> None:
        if device == "light":
            brightness = int(payload.get("brightness", 100 if payload.get("lightOn") else 0))
            light_on = bool_value(payload.get("lightOn", brightness > 0))
            set_device(conn, "light", "on" if light_on else "off", brightness if light_on else 0)
        elif device == "fan":
            fan_on = bool_value(payload.get("fanOn"))
            set_device(conn, "fan", "on" if fan_on else "off", int(fan_on))
        elif device == "ac":
            ac_on = bool_value(payload.get("acOn"))
            set_device(conn, "ac", "on" if ac_on else "off", int(ac_on))
        elif device == "door":
            door_open = bool_value(payload.get("doorOpen"))
            set_device(conn, "door", "open" if door_open else "locked", int(door_open))
        elif device == "window":
            window_open = bool_value(payload.get("windowOpen"))
            set_device(conn, "window", "open" if window_open else "closed", int(window_open))
        elif device == "threshold":
            threshold = float(payload.get("threshold", 30))
            set_device(conn, "threshold", "set", threshold)
        else:
            raise ValueError(f"Unsupported device: {device}")

    def update_from_telemetry(self, conn: sqlite3.Connection, payload: dict) -> None:
        if "temperature" in payload:
            temperature = float(payload["temperature"])
            set_device(conn, "temperature", "normal", temperature)
        if "brightness" in payload:
            brightness = int(payload["brightness"])
            set_device(conn, "light", "on" if brightness > 0 else "off", brightness)
        if "doorOpen" in payload:
            self.update_device(conn, "door", {"doorOpen": payload["doorOpen"]})
        if "windowOpen" in payload:
            self.update_device(conn, "window", {"windowOpen": payload["windowOpen"]})
        if "fanOn" in payload:
            self.update_device(conn, "fan", {"fanOn": payload["fanOn"]})
        if "acOn" in payload:
            self.update_device(conn, "ac", {"acOn": payload["acOn"]})
        devices = get_device_map(conn)
        if devices["temperature"]["numeric_value"] >= devices["threshold"]["numeric_value"]:
            set_device(conn, "fan", "on", 1)


def main() -> None:
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), SmartHomeHandler)
    print(f"Smart home backend running at http://{HOST}:{PORT}")
    print(f"Database: {DB_PATH}")
    server.serve_forever()


if __name__ == "__main__":
    main()
