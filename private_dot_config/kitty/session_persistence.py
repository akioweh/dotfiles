from kitty.fast_data_types import IMPERATIVE_CLOSE_REQUESTED, add_timer


def checkpoint(boss):
    if (
        not boss.desktop_session_ending
        and not boss.is_quitting
        and any(boss.all_windows)
    ):
        boss.save_session_at_logout()


def on_load(boss, data):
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


def on_quit(boss, window, data):
    if data["confirmed"]:
        checkpoint(boss)
