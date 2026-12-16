"""Run every OOP example, challenge solution (`slug~ch`) in all seven languages and save the real output."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from example_runner import main

sys.exit(1 if main(pathlib.Path(__file__).parent, cs="7.3", cpp="c++17") else 0)
