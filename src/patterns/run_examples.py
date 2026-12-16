"""Run every pattern example and save its real output, so pages show what the code prints."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from example_runner import main

main(pathlib.Path(__file__).parent)
