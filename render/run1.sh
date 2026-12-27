cd /home/claude/facewise/render
python3 wall.py 120 12 > w0.log 2>&1
python3 scene.py am 70 16 ../qa/room_am.png >> w0.log 2>&1
