from functools import wraps

from kitty.layout.stack import Stack


def on_load(boss, data):
    do_layout = Stack.do_layout

    @wraps(do_layout)
    def layout_with_zoom_border(layout, windows):
        layout.must_draw_borders = len(windows.groups) > 1
        return do_layout(layout, windows)

    Stack.do_layout = layout_with_zoom_border
