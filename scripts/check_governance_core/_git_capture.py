import subprocess
import threading
import time


MAX_STDOUT_BYTES = 16 * 1024 * 1024
MAX_STDERR_BYTES = 64 * 1024
READ_CHUNK_BYTES = 64 * 1024
TIMEOUT_SECONDS = 30.0
CLEANUP_SECONDS = 5.0


def _read_bounded_pipe(pipe, *, limit, label, output, failure, failed):
    try:
        while not failed.is_set():
            chunk = pipe.read(min(READ_CHUNK_BYTES, max(1, limit + 1 - len(output))))
            if not chunk:
                return
            output.extend(chunk)
            if len(output) > limit:
                del output[limit:]
                failure.append(f"Git inventory {label} exceeded {limit} bytes")
                failed.set()
                return
    except (OSError, RuntimeError) as exc:
        failure.append(f"Unable to read Git inventory {label}: {exc}")
        failed.set()


def bounded_capture(command, *, label):
    process, primary, stdout, stderr = None, None, bytearray(), bytearray()
    capture_failures, cleanup_failures, started = [], [], []
    failed = threading.Event()
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        readers = [threading.Thread(target=_read_bounded_pipe, daemon=True, kwargs={
            "pipe": pipe, "limit": limit, "label": name, "output": output, "failure": capture_failures, "failed": failed})
            for pipe, limit, name, output in ((process.stdout, MAX_STDOUT_BYTES, "stdout", stdout),
                                              (process.stderr, MAX_STDERR_BYTES, "stderr", stderr))]
        for reader in readers:
            reader.start()
            started.append(reader)
        deadline = time.monotonic() + TIMEOUT_SECONDS
        while process.poll() is None and not failed.is_set():
            if time.monotonic() >= deadline:
                primary = f"Unable to enumerate {label} with git ls-files: timed out after {TIMEOUT_SECONDS:g} seconds"
                failed.set()
                break
            failed.wait(0.01)
    except (OSError, RuntimeError) as exc:
        primary = f"Unable to enumerate {label} with git ls-files: {exc}"
    finally:
        if process is not None:
            if process.poll() is None:
                try:
                    process.kill()
                except OSError as exc:
                    cleanup_failures.append(f"kill failed: {exc}")
            try:
                process.wait(timeout=CLEANUP_SECONDS)
            except (OSError, subprocess.TimeoutExpired) as exc:
                cleanup_failures.append(f"reap failed: {exc}")
            live = set()
            for index, reader in enumerate(started):
                reader.join(timeout=CLEANUP_SECONDS)
                if reader.is_alive():
                    cleanup_failures.append(f"{reader.name} did not stop before pipe close")
                    live.add(index)
            for index, (pipe_name, pipe) in enumerate((("stdout", process.stdout), ("stderr", process.stderr))):
                if pipe is not None and index in live:
                    cleanup_failures.append(f"{pipe_name} left open because its reader is still active")
                elif pipe is not None:
                    try:
                        pipe.close()
                    except (OSError, RuntimeError, ValueError) as exc:
                        cleanup_failures.append(f"{pipe_name} close failed: {exc}")
    primary = primary or (capture_failures[0] if capture_failures else None)
    if cleanup_failures:
        detail = "; ".join(cleanup_failures)
        primary = f"{primary}; cleanup also failed: {detail}" if primary else f"Unable to clean up git inventory for {label}: {detail}"
    return bytes(stdout), bytes(stderr), process.returncode if process is not None else None, primary
