import os
import shutil

root = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
shutil.copyfile(os.path.join(root, "keyframes.jpg"), out)
print(out)
