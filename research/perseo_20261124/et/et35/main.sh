set -eu
cd "$(dirname "$0")"
python common.py
python diagnostic.py
python learn.py
python -c "from diagnostic import replays;replays()"
python bridge.py
python accounts.py
python audit.py
python influence.py
python stages.py
python summary.py
