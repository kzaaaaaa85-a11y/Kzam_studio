# Cheesecake journey reel

22.5 s vertical 3D reel, same method as the burger reel: origin hook, build on a belt, hero shot, logo.

Needs `burger-journey/`, `coffee-journey/`, `fonts/` and `motion-reel/` beside this folder. They are on branch `claude/kind-fermat-5kihza`.

1. `pip install bpy==5.3.1 numpy pillow` (Python 3.13)
2. `python scene.py` then `python hook.py`
3. `python render.py hook.blend fh 1 60` and `python render.py cake.blend fm 1 480` (resumable)
4. `python audio.py`, `python cap.py`
5. `./finish.sh out.mp4 audio.wav` (`audio_low.wav` leaves room for a voiceover)
