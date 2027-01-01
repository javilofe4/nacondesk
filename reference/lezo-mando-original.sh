#!/bin/bash

antimicrox "$@" &

exec 9>"$XDG_RUNTIME_DIR/lezo-mando.lock"
flock -n 9 || exit 0

sleep 2
PID=""

while pgrep -u "$USER" -x antimicrox >/dev/null; do
    if ! kill -0 "$PID" 2>/dev/null; then
        python3 "$HOME/.local/bin/mando-nacon.py" \
        >> "$HOME/.local/state/mando-nacon.log" 2>&1 9>&- &
        PID=$!
    fi
    sleep 2
done

if [ -n "$PID" ]; then
    kill "$PID" 2>/dev/null
fi
