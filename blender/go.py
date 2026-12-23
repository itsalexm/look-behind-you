"""Entry: blender -b --python go.py -- <name> <script> [args]. Puts this folder on the path and logs any crash."""
import sys, os, runpy, traceback
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); i=sys.argv.index("--")+1; name,script=sys.argv[i],sys.argv[i+1]; os.makedirs(os.path.join(H,"out"),exist_ok=True); sys.argv=sys.argv[:i]+[name]+sys.argv[i+2:]
try: runpy.run_path(os.path.join(H,script),run_name="__main__")
except BaseException: open(os.path.join(H,"out",name+".log"),"a").write(traceback.format_exc()+"\nFAILED\n")
