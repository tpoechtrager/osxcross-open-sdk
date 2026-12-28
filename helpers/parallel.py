# SPDX-License-Identifier: GPL-2.0-only
"""Run independent parts of a helper at the same time.

cpus() is the number of processes that a build may use: OPEN_SDK_CPUS (make-open-sdk.sh --jobs sets it, the share
of each build), else the CPUs that this process may run on.

fork_map() is for work in Python itself (parsing clang's AST dumps), which threads would not speed up.  It forks
once per item, so it needs neither semaphores nor a way to send the function to another interpreter.  The results
are in the order of the items, whatever the order in which the processes end."""
import os
import pickle
import signal
import sys
import tempfile
import traceback


def cpus():
    value = os.environ.get("OPEN_SDK_CPUS", "")
    if value:
        if not value.isdigit() or int(value) < 1:
            sys.exit("parallel.py: OPEN_SDK_CPUS expects a whole number, at least 1, not '%s'" % value)
        return int(value)
    if hasattr(os, "sched_getaffinity"):
        return len(os.sched_getaffinity(0))
    return os.cpu_count() or 1


def _child(func, item, out):
    """Runs in the forked process: write (ok, result or error) to the file OUT and end without the exit handlers
    of the parent."""
    status = 1
    try:
        try:
            res = (True, func(item))
        except SystemExit as e:
            res = (False, e.code)
        except Exception:
            res = (False, traceback.format_exc())
        with open(out, "wb") as f:
            pickle.dump(res, f, pickle.HIGHEST_PROTOCOL)
        status = 0
    finally:
        os._exit(status)


def fork_map(func, items, workers=None):
    """[func(i) for i in ITEMS], up to WORKERS (default: cpus()) at the same time.  An item that fails (also with
    sys.exit) ends the whole with the message of the first failed item, after the running ones have ended."""
    items = list(items)
    workers = min(workers or cpus(), len(items))
    if workers <= 1:
        return [func(i) for i in items]
    sys.stdout.flush()
    sys.stderr.flush()
    with tempfile.TemporaryDirectory() as td:
        running = {}   # pid: index of the item
        results = [None] * len(items)
        started = 0
        failed = False
        try:
            while running or (started < len(items) and not failed):
                while started < len(items) and len(running) < workers and not failed:
                    pid = os.fork()
                    if pid == 0:
                        _child(func, items[started], os.path.join(td, str(started)))
                    running[pid] = started
                    started += 1
                pid, _ = os.wait()
                if pid not in running:
                    continue
                i = running.pop(pid)
                try:
                    with open(os.path.join(td, str(i)), "rb") as f:
                        results[i] = pickle.load(f)
                except (OSError, EOFError, pickle.UnpicklingError):
                    results[i] = (False, "parallel.py: a process ended without a result (killed, or out of memory?)")
                failed = failed or not results[i][0]
        finally:
            for pid in running:
                os.kill(pid, signal.SIGTERM)
                os.waitpid(pid, 0)
    for res in results:
        if res is not None and not res[0]:
            sys.exit(res[1])
    return [res[1] for res in results]
