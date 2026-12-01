# HyperFrames proof of concept

Balaji's tips suggested HyperFrames. This is a working proof of concept: scene 1 of the Gold sample
(quote, 50,000-word counter, Gold badge) rebuilt as a HyperFrames HTML composition with GSAP motion,
phrase captions and the narration track, rendered by `npx hyperframes render` to `gold_scene1.mp4`.

What it shows: the storyboard JSON has everything a HyperFrames composition needs (shots, timing,
on-screen text, VO excerpt), so an HTML+GSAP renderer is a drop-in alternative backend to
`sherpa2video/render_video.py` when richer motion graphics are wanted. `npx hyperframes audio` also
gives onset/loudness measurement for free.

Not done: a full JSON-to-HTML converter. The POC composition was written by hand from the storyboard.
