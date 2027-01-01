"""Assign stable v3 catalog paths and embed actual thumbnails for new native assets."""
from pathlib import Path
import sys,runpy,bpy
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import core
assert bpy.app.background
core.ROOT=p.parents[1]
core.OUT=p.parent
args=sys.argv[sys.argv.index('--')+1:]
assert args and all(s in list('EFGH') for s in args)
runpy.run_path(str(p/'finish.py'),run_name='__main__')
