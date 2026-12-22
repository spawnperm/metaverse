#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bg_run: долгие команды фоном + опрос лога (песочницы с лимитом вызова ~20 с).

Паттерн: start (Popen, start_new_session) -> короткие вызовы tail/wait/status.
Нюанс: завершившийся процесс может остаться zombie — проверяй лог, не только pid.
Только stdlib.
"""
import argparse
import os
import subprocess
import sys
import time


def start(cmd, log_path):
    log = open(log_path, "ab")
    p = subprocess.Popen(cmd, stdout=log, stderr=log, start_new_session=True)
    return p.pid


def tail(log_path, n=40):
    try:
        with open(log_path, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        return ""
    lines = data.decode("utf-8", "replace").splitlines()
    return "\n".join(lines[-n:])


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def wait_for(log_path, marker, timeout=10.0, interval=0.2):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                if marker in f.read():
                    return True
        except FileNotFoundError:
            pass
        time.sleep(interval)
    return False


def main(argv=None):
    ap = argparse.ArgumentParser(description="Фоновый запуск + опрос лога")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start")
    s.add_argument("--log", required=True)
    s.add_argument("command", nargs=argparse.REMAINDER)
    t = sub.add_parser("tail")
    t.add_argument("log")
    t.add_argument("-n", type=int, default=40)
    st = sub.add_parser("status")
    st.add_argument("pid", type=int)
    w = sub.add_parser("wait")
    w.add_argument("log")
    w.add_argument("marker")
    w.add_argument("--timeout", type=float, default=10.0)
    a = ap.parse_args(argv)
    if a.cmd == "start":
        cmd = a.command
        if cmd and cmd[0] == "--":
            cmd = cmd[1:]
        if not cmd:
            print("Ошибка: укажи команду после --", file=sys.stderr)
            return 2
        print(start(cmd, a.log))
    elif a.cmd == "tail":
        print(tail(a.log, a.n))
    elif a.cmd == "status":
        print("alive" if alive(a.pid) else "finished")
    elif a.cmd == "wait":
        ok = wait_for(a.log, a.marker, a.timeout)
        print("FOUND" if ok else "TIMEOUT")
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
