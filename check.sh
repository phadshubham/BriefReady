set -eu
python -m unittest -v
python -m uvicorn app:app --port 8765 &
server=$!
trap 'kill "$server"' EXIT
sleep 2
kill -0 "$server"
python smoke.py
