"""Several threads make this process's first failed overload match at the same moment.

A failed match makes pythonnet decode a Python error (PythonException.TryDecodePyErr),
which imports clr.interop through a Lazy<PyObject> the first time. Run as a fresh
process, so that the Lazy has not been created yet.
"""

import os
import sys
import threading

import clr  # noqa: F401 -- starts the runtime
import System

n_threads = max(os.cpu_count() or 1, 4)
barrier = threading.Barrier(n_threads)
errors = []


def worker():
    barrier.wait()
    try:
        System.Math.Abs("not a number")
    except TypeError:
        pass  # the expected "No method matches given arguments"
    except BaseException as e:
        errors.append(repr(e))


threads = [threading.Thread(target=worker) for _ in range(n_threads)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(errors)
sys.exit(1 if errors else 0)
