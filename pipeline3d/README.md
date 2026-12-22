# Actually Happened 3D pipeline (Blender Workbench)
Template: cafeteria tray video. Copy folder, rewrite script.py (LINES), scene.py (build), anim.py (apply + @shot cams), post.py (HUD/caption/sfx).
Setup: pip install --break-system-packages bpy kokoro-onnx soundfile cairocffi opencv-python-headless; apt xvfb; fonts Montserrat.
1) python3 gen.py  -> voice + meta.json
2) for i in 0 1: LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a -s "-screen 0 1920x1080x24" python3 anim.py $i 2   (~3s/frame)
   preview: PREV=2.5,10 ... python3 anim.py 0 1 ; python3 post.py prev 2.5 10
3) python3 post.py render -> mp4
