#!/bin/bash

APP_DIR="/Users/kyraatekwana/Projects/media-converter"
PORT=5111
LOG="/tmp/media-converter.log"
PIDFILE="/tmp/media-converter.pid"

# Kill any existing instance
if [ -f "$PIDFILE" ]; then
    kill $(cat "$PIDFILE") 2>/dev/null
    rm -f "$PIDFILE"
fi
lsof -ti:$PORT 2>/dev/null | xargs kill -9 2>/dev/null
sleep 0.5

# Start the server
cd "$APP_DIR"
"$APP_DIR/venv/bin/python3" app.py > "$LOG" 2>&1 &
SERVER_PID=$!
echo $SERVER_PID > "$PIDFILE"

# Wait for server to be ready
for i in {1..20}; do
    if curl -s http://localhost:$PORT > /dev/null 2>&1; then
        break
    fi
    sleep 0.3
done

# Open in default browser
open "http://localhost:$PORT"

# Clean up server when the app is quit
trap "kill $SERVER_PID 2>/dev/null; rm -f $PIDFILE" EXIT INT TERM

# Keep app alive — wait on the server process
wait $SERVER_PID
