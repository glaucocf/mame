"""Run one Windows research worker, suspended until its CPU job limit is set.

Default budget: 25% of one logical processor, at most 5% of the whole CPU.
This is a scheduling budget, not a temperature guarantee. Never loads a core.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def run(command, seconds=300, core_percent=25, process_limit=1):
    if os.name != 'nt':
        raise RuntimeError('This launcher requires Windows Job Objects.')
    k = C.WinDLL('kernel32', use_last_error=True)
    class STARTUPINFO(C.Structure):
        _fields_ = [('cb', W.DWORD), ('lpReserved', W.LPWSTR),
                    ('lpDesktop', W.LPWSTR), ('lpTitle', W.LPWSTR),
                    ('dwX', W.DWORD), ('dwY', W.DWORD),
                    ('dwXSize', W.DWORD), ('dwYSize', W.DWORD),
                    ('dwXCountChars', W.DWORD), ('dwYCountChars', W.DWORD),
                    ('dwFillAttribute', W.DWORD), ('dwFlags', W.DWORD),
                    ('wShowWindow', W.WORD), ('cbReserved2', W.WORD),
                    ('lpReserved2', C.POINTER(W.BYTE)), ('hStdInput', W.HANDLE),
                    ('hStdOutput', W.HANDLE), ('hStdError', W.HANDLE)]
    class PROCESSINFO(C.Structure):
        _fields_ = [('hProcess', W.HANDLE), ('hThread', W.HANDLE),
                    ('dwProcessId', W.DWORD), ('dwThreadId', W.DWORD)]
    class BASICLIMIT(C.Structure):
        _fields_ = [('PerProcessUserTimeLimit', C.c_longlong),
                    ('PerJobUserTimeLimit', C.c_longlong), ('LimitFlags', W.DWORD),
                    ('MinimumWorkingSetSize', C.c_size_t),
                    ('MaximumWorkingSetSize', C.c_size_t),
                    ('ActiveProcessLimit', W.DWORD), ('Affinity', C.c_size_t),
                    ('PriorityClass', W.DWORD), ('SchedulingClass', W.DWORD)]
    class IOCOUNTERS(C.Structure):
        _fields_ = [(n, C.c_ulonglong) for n in
                    ('ReadOperationCount', 'WriteOperationCount', 'OtherOperationCount',
                     'ReadTransferCount', 'WriteTransferCount', 'OtherTransferCount')]
    class EXTENDEDLIMIT(C.Structure):
        _fields_ = [('BasicLimitInformation', BASICLIMIT), ('IoInfo', IOCOUNTERS),
                    ('ProcessMemoryLimit', C.c_size_t), ('JobMemoryLimit', C.c_size_t),
                    ('PeakProcessMemoryUsed', C.c_size_t), ('PeakJobMemoryUsed', C.c_size_t)]
    class CPURATE(C.Structure):
        _fields_ = [('ControlFlags', W.DWORD), ('CpuRate', W.DWORD)]
    declarations = {
        'CreateMutexW': ([C.c_void_p, W.BOOL, W.LPCWSTR], W.HANDLE),
        'CreateJobObjectW': ([C.c_void_p, W.LPCWSTR], W.HANDLE),
        'SetInformationJobObject': ([W.HANDLE, C.c_int, C.c_void_p, W.DWORD], W.BOOL),
        'AssignProcessToJobObject': ([W.HANDLE, W.HANDLE], W.BOOL),
        'SetProcessAffinityMask': ([W.HANDLE, C.c_size_t], W.BOOL),
        'GetProcessAffinityMask': ([W.HANDLE, C.POINTER(C.c_size_t), C.POINTER(C.c_size_t)], W.BOOL),
        'GetCurrentProcess': ([], W.HANDLE),
        'CreateProcessW': ([W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p,
                            W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR,
                            C.POINTER(STARTUPINFO), C.POINTER(PROCESSINFO)], W.BOOL),
        'ResumeThread': ([W.HANDLE], W.DWORD),
        'WaitForSingleObject': ([W.HANDLE, W.DWORD], W.DWORD),
        'GetExitCodeProcess': ([W.HANDLE, C.POINTER(W.DWORD)], W.BOOL),
        'GetProcessTimes': ([W.HANDLE, C.POINTER(W.FILETIME), C.POINTER(W.FILETIME),
                             C.POINTER(W.FILETIME), C.POINTER(W.FILETIME)], W.BOOL),
        'TerminateJobObject': ([W.HANDLE, W.UINT], W.BOOL),
        'TerminateProcess': ([W.HANDLE, W.UINT], W.BOOL),
        'CloseHandle': ([W.HANDLE], W.BOOL),
        'ReleaseMutex': ([W.HANDLE], W.BOOL),
    }
    for name, (args, result) in declarations.items():
        getattr(k, name).argtypes = args
        getattr(k, name).restype = result
    def checked(ok):
        if not ok:
            raise C.WinError(C.get_last_error())
        return ok
    mutex = checked(k.CreateMutexW(None, True, 'Local\\1943hybrid_console_research_single_worker'))
    if C.get_last_error() == 183:
        k.CloseHandle(mutex)
        raise RuntimeError('Another limited research task is already running.')
    job = None
    pi = PROCESSINFO()
    try:
        job = checked(k.CreateJobObjectW(None, None))
        limits = EXTENDEDLIMIT()
        # Kill the child if this controller exits; reject additional child processes.
        limits.BasicLimitInformation.LimitFlags = 0x2000 | 0x8
        limits.BasicLimitInformation.ActiveProcessLimit = process_limit
        checked(k.SetInformationJobObject(job, 9, C.byref(limits), C.sizeof(limits)))
        cpu_count = os.cpu_count() or 1
        rate = max(1, min(500, int(core_percent * 100 / cpu_count)))
        cpu = CPURATE(0x1 | 0x4, rate)  # ENABLE | HARD_CAP
        checked(k.SetInformationJobObject(job, 15, C.byref(cpu), C.sizeof(cpu)))
        si = STARTUPINFO()
        si.cb = C.sizeof(si)
        logs = Path(__file__).resolve().parents[2] / 'captures/pce_ineditas_01/execucoes'
        logs.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        log_path = logs / f'{stamp}_{Path(command[2]).stem}.log'
        bootstrap = ("import runpy,sys,os; os.environ['CODEX_CPU_LIMITED_WORKER']='1'; log=sys.argv.pop(1); "
                     "sys.stdout=sys.stderr=open(log,'w',buffering=1,encoding='utf-8'); "
                     "sys.argv=sys.argv[1:]; "
                     "sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(sys.argv[0]))); "
                     "runpy.run_path(sys.argv[0],run_name='__main__')")
        worker_command = [command[0], '-u', '-c', bootstrap, str(log_path), *command[2:]]
        cmd = C.create_unicode_buffer(subprocess.list2cmdline(worker_command))
        checked(k.CreateProcessW(None, cmd, None, None, False,
                                 0x4 | 0x40 | 0x08000000, None, None,
                                 C.byref(si), C.byref(pi)))
        checked(k.AssignProcessToJobObject(job, pi.hProcess))
        process_mask, system_mask = C.c_size_t(), C.c_size_t()
        checked(k.GetProcessAffinityMask(k.GetCurrentProcess(), C.byref(process_mask), C.byref(system_mask)))
        # Keep a single allowed logical CPU. The highest CPU was repeatedly
        # saturated by unrelated normal-priority work, starving idle captures.
        # Prefer the lowest allowed CPU; quota and idle priority stay unchanged.
        affinity = process_mask.value & -process_mask.value
        checked(k.SetProcessAffinityMask(pi.hProcess, affinity))
        print(f'PID {pi.dwProcessId}; CPU hard cap {rate / 100:.2f}% total; '
              f'one logical processor; idle priority; wall limit {seconds}s.', flush=True)
        print(f'Log: {log_path}', flush=True)
        if k.ResumeThread(pi.hThread) == 0xffffffff:
            raise C.WinError(C.get_last_error())
        started = time.monotonic()
        timed_out = False
        while k.WaitForSingleObject(pi.hProcess, 500) == 258:
            if time.monotonic() - started >= seconds:
                checked(k.TerminateJobObject(job, 124))
                print('Wall limit reached; worker stopped.', flush=True)
                k.WaitForSingleObject(pi.hProcess, 5000)
                timed_out = True
                break
        code = W.DWORD()
        checked(k.GetExitCodeProcess(pi.hProcess, C.byref(code)))
        creation, exit_time, kernel, user = (W.FILETIME() for _ in range(4))
        checked(k.GetProcessTimes(pi.hProcess, C.byref(creation), C.byref(exit_time),
                                 C.byref(kernel), C.byref(user)))
        cpu_seconds = sum((t.dwHighDateTime << 32) + t.dwLowDateTime for t in (kernel, user)) / 1e7
        elapsed = time.monotonic() - started
        metrics = dict(command=command, pid=pi.dwProcessId, cpu_cap_total_percent=rate / 100,
                       affinity_mask=affinity, logical_processors=cpu_count,
                       priority='idle', active_process_limit=process_limit, wall_limit_seconds=seconds,
                       elapsed_seconds=elapsed, cpu_seconds=cpu_seconds,
                       average_total_cpu_percent=cpu_seconds / max(elapsed, .001) / cpu_count * 100,
                       exit_code=code.value, timed_out=timed_out)
        log_path.with_suffix('.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
        if log_path.exists():
            print(log_path.read_text(encoding='utf-8'), end='', flush=True)
        print(f'CPU used {cpu_seconds:.2f}s over {elapsed:.2f}s wall; '
              f'average {metrics["average_total_cpu_percent"]:.2f}% total.', flush=True)
        return code.value
    finally:
        if pi.hProcess:
            k.TerminateProcess(pi.hProcess, 125)  # harmless if already finished
        for handle in (pi.hThread, pi.hProcess, job):
            if handle:
                k.CloseHandle(handle)
        k.ReleaseMutex(mutex)
        k.CloseHandle(mutex)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=int, default=300)
    parser.add_argument('--core-percent', type=int, choices=range(1, 51), default=25)
    parser.add_argument('--build-processes',type=int,choices=range(1,9),default=1,
                        help='Compiler subprocess allowance; default research limit remains one')
    parser.add_argument('--campaign',action='store_true',help='Explicit long native campaigns; same CPU cap, wall timeout up to 7200s')
    parser.add_argument('script', type=Path)
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not 1 <= args.seconds <= (7200 if args.campaign else 600):
        parser.error('--seconds must be 1..600, or 1..7200 with --campaign. CPU cap is unchanged.')
    sys.exit(run([sys.executable, '-u', str(args.script), *args.arguments],
                 args.seconds, args.core_percent,args.build_processes))
