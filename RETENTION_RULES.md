# Retention rules (every video, before posting)
Watch it as a bored 15-year-old scrolling at 1 AM who swipes on anything slightly boring. Mark every second they would swipe, fix the worst, tighten cuts, recheck until nothing is left.
Run `python3 audit.py video.mp4`. It must pass:
- threat/question on screen AND spoken in the first second; first cut by 1.5s
- average shot about 1s, none over 2s
- no static seconds, no quiet gaps over 0.35s
- each line adds something new (no recap, no filler intro)
- last line flows into the first line (loop)
Channel baseline Dec 2026: ~40% leave instantly, ~60% average watched.
