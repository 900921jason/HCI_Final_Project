import os
import sys

# 讓測試可以 import Codes/ 底下的模組
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Codes"))
os.environ.setdefault("MPLBACKEND", "Agg")
