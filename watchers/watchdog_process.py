"""
Keep watcher processes running. Bronze-friendly: respawns if a child exits.

Edit CHILDREN below or set AI_WATCHER_CHILDREN as JSON array of strings:
'["python filesystem_watcher.py", ...]'

On Windows, run from the `watchers` directory or set PYTHONPATH.
"""

from __future__ import annotations

import json
import logging
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] watchdog: %(message)s",
)
logger = logging.getLogger("watchdog")

CHECK_INTERVAL_SEC = 60


def _default_children(watchers_dir: Path) -> list[list[str]]:
    py = sys.executable
    return [
        [py, str(watchers_dir / "filesystem_watcher.py")],
    ]


def _parse_children(raw: str | None, watchers_dir: Path) -> list[list[str]]:
    if raw:
        try:
            lines = json.loads(raw)
            if isinstance(lines, list):
                out: list[list[str]] = []
                for s in lines:
                    if isinstance(s, str):
                        out.append(shlex.split(s))
                    elif isinstance(s, list) and all(isinstance(x, str) for x in s):
                        out.append(list(s))
                return out
        except json.JSONDecodeError:
            logger.warning("Invalid AI_WATCHER_CHILDREN JSON; using defaults")
    return _default_children(watchers_dir)


def main() -> None:
    watchers_dir = Path(__file__).resolve().parent
    env = os.environ.copy()
    env.setdefault("AI_EMPLOYEE_VAULT", str(watchers_dir.parent / "AI_Employee_Vault"))

    specs = _parse_children(os.environ.get("AI_WATCHER_CHILDREN"), watchers_dir)
    procs: list[subprocess.Popen[bytes] | None] = [None] * len(specs)

    logger.info("Watching %d child command(s); interval %ss", len(specs), CHECK_INTERVAL_SEC)

    try:
        while True:
            for i, argv in enumerate(specs):
                p = procs[i]
                if p is None or p.poll() is not None:
                    if p is not None and p.poll() is not None:
                        logger.warning("Restarting (exit %s): %s", p.returncode, argv)
                    logger.info("Starting: %s", " ".join(argv))
                    procs[i] = subprocess.Popen(argv, cwd=str(watchers_dir), env=env)
            time.sleep(CHECK_INTERVAL_SEC)
    except KeyboardInterrupt:
        logger.info("Stopping children...")
        for p in procs:
            if p is not None and p.poll() is None:
                p.terminate()
        for p in procs:
            if p is not None:
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill()


if __name__ == "__main__":
    main()
