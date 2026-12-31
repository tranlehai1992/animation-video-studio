from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets'))
from character import _sprite,_pose_num
im=_sprite(_pose_num('pointing'),12,'curious');im.crop(im.getbbox()).save(sys.argv[1])
