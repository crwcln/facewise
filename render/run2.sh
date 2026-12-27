cd /home/claude/facewise/render
python3 dewey.py 460 44 body,head
python3 wall.py 330 40
python3 scene.py am 220 56 /home/claude/facewise/render/out/bg_am.png
python3 scene.py pm 220 56 /home/claude/facewise/render/out/bg_pm.png
echo RUN2DONE
