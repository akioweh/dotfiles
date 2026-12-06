import ctypes
import errno
import os
import tempfile
from functools import wraps

from kitty import logout_session
from kitty.fast_data_types import IMPERATIVE_CLOSE_REQUESTED, add_timer


def install_atomic_snapshot_writer():
    """
    Write in a temporary location, then atomically swap.
    Kinda complicated and filesystem-dependent due to snapshots being whole directory trees.
    """
    save_snapshot = logout_session.save_snapshot

    renameat2 = ctypes.CDLL(None, use_errno=True).renameat2
    renameat2.argtypes = (
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    )
    AT_FDCWD, RENAME_EXCHANGE = -100, 2

    def atomic_replace_dir(src, dst):
        if (
            renameat2(
                AT_FDCWD, os.fsencode(src), AT_FDCWD, os.fsencode(dst), RENAME_EXCHANGE
            )
            == 0
        ):
            return
        err = ctypes.get_errno()
        if err != errno.ENOENT:
            raise OSError(err, os.strerror(err), dst)
        os.rename(src, dst)

    @wraps(save_snapshot)
    def atomic_save(base, pid, *args, **kwargs):
        os.makedirs(base, mode=0o700, exist_ok=True)
        path = os.path.join(base, str(pid))
        with tempfile.TemporaryDirectory(prefix=".checkpoint-", dir=base) as staging:
            new = save_snapshot(staging, pid, *args, **kwargs)
            atomic_replace_dir(new, path)
        return path

    logout_session.save_snapshot = atomic_save


def checkpoint(boss):
    if (
        not boss.desktop_session_ending
        and not boss.is_quitting
        and any(boss.all_windows)
    ):
        boss.save_session_at_logout()


def on_load(boss, data):
    install_atomic_snapshot_writer()
    add_timer(lambda timer_id: checkpoint(boss), 0.1, False)
    add_timer(lambda timer_id: checkpoint(boss), 15.0, True)

    # wrapper around internal hook: save session when last window quits
    mark_for_close = boss.mark_os_window_for_close

    def mark_os_window_for_close(os_window_id, request_type=IMPERATIVE_CLOSE_REQUESTED):
        if (
            request_type == IMPERATIVE_CLOSE_REQUESTED
            and len(boss.os_window_map) == 1
            and os_window_id in boss.os_window_map
        ):
            checkpoint(boss)
        mark_for_close(os_window_id, request_type)

    boss.mark_os_window_for_close = mark_os_window_for_close


def on_close(boss, window, data):
    if data["reason"] == "window":
        # Shell exit bypasses the OS-window close hook, but the pane is still serializable here.
        windows = boss.all_windows
        if next(windows, None) is window and next(windows, None) is None:
            checkpoint(boss)


def on_quit(boss, window, data):
    if data["confirmed"]:
        checkpoint(boss)
