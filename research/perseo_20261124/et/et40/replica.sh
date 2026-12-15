set -eu
cd "$(dirname "$0")"
python -u data40.py
python -u models.py
python -u books.py
python -u check44.py
python -u evaluate.py
python -u attribution.py
python -u diagnosi45.py
