"""GAME.EXE with the movie texts, SCPS_190.05 unchanged -> work/new/COBRA_GN.   python -X utf8 tools/programs.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moviesubs, paths
if __name__ == "__main__":
    e = moviesubs.apply(open(os.path.join(paths.ROOT, "work", "disc", "COBRA_GN", "GAME.EXE"), "rb").read())
    open(os.path.join(paths.ROOT, "work", "new", "COBRA_GN", "GAME.EXE"), "wb").write(e); print("GAME.EXE written")
