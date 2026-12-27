set -e
cd /home/claude/facewise/render
python3 scene.py am 220 56 /home/claude/facewise/render/out/bg_am.png
python3 scene.py pm 220 56 /home/claude/facewise/render/out/bg_pm.png
python3 layers.py 480 40
echo ALLDONE
