import sys
from pathlib import Path

# Rend le paquet `src` importable depuis la racine du projet
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
