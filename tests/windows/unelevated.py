"""Runs a command without the rights of an administrator and waits for it: the token that Windows gives a normal user (SaferCreateLevel)."""
import ctypes
import msvcrt
import subprocess
from ctypes import wintypes as w

NORMAL_USER, USER_SCOPE, OPEN = 0x20000, 2, 1
SUSPENDED, NO_WINDOW, UNICODE = 0x4, 0x08000000, 0x400
ENDS_WITH_JOB = 0x2000


class Startup(ctypes.Structure):
    _fields_ = [("cb", w.DWORD), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR), ("title", w.LPWSTR), *((n, w.DWORD) for n in ("x", "y", "wide", "high", "columns", "rows", "fill", "flags")),
                ("show", w.WORD), ("more", w.WORD), ("most", ctypes.c_void_p), ("input", w.HANDLE), ("output", w.HANDLE), ("error", w.HANDLE)]


class Process(ctypes.Structure):
    _fields_ = [("process", w.HANDLE), ("thread", w.HANDLE), ("id", w.DWORD), ("thread_id", w.DWORD)]


class Limits(ctypes.Structure):
    _fields_ = [("times", ctypes.c_int64 * 2), ("flags", w.DWORD), ("sets", ctypes.c_size_t * 2), ("active", w.DWORD), ("affinity", ctypes.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD),
                ("counters", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]


def run(words, folder, log, seconds):
    """Its exit code; None when it took longer, and then everything that it started is ended. What it says goes into `log`."""
    kernel, rights = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("advapi32", use_last_error=True)
    kernel.CreateJobObjectW.restype = w.HANDLE

    def sure(right):
        if not right:
            raise ctypes.WinError(ctypes.get_last_error())
    level, token, made, begin = w.HANDLE(), w.HANDLE(), Process(), Startup()
    sure(rights.SaferCreateLevel(USER_SCOPE, NORMAL_USER, OPEN, ctypes.byref(level), None))
    sure(rights.SaferComputeTokenFromLevel(level, None, ctypes.byref(token), 0, None))
    job, limits = w.HANDLE(kernel.CreateJobObjectW(None, None)), Limits(flags=ENDS_WITH_JOB)
    sure(job and kernel.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits)))
    try:
        with open(log, "wb") as out, open("NUL", "rb") as nothing:
            for handle in (out, nothing):
                sure(kernel.SetHandleInformation(w.HANDLE(msvcrt.get_osfhandle(handle.fileno())), 1, 1))
            begin.cb, begin.flags, begin.input = ctypes.sizeof(begin), 0x100, msvcrt.get_osfhandle(nothing.fileno())
            begin.output = begin.error = msvcrt.get_osfhandle(out.fileno())
            line = ctypes.create_unicode_buffer(subprocess.list2cmdline(words))
            sure(rights.CreateProcessAsUserW(token, None, line, None, None, True, SUSPENDED | NO_WINDOW | UNICODE, None, str(folder), ctypes.byref(begin), ctypes.byref(made)))
        if not kernel.AssignProcessToJobObject(job, w.HANDLE(made.process)):
            error = ctypes.WinError(ctypes.get_last_error())
            kernel.TerminateProcess(w.HANDLE(made.process), 1)
            raise error
        kernel.ResumeThread(w.HANDLE(made.thread))
        if kernel.WaitForSingleObject(w.HANDLE(made.process), int(seconds * 1000)):
            return None
        code = w.DWORD()
        sure(kernel.GetExitCodeProcess(w.HANDLE(made.process), ctypes.byref(code)))
        return code.value
    finally:
        kernel.CloseHandle(job)     # with it ends whatever is still at work
