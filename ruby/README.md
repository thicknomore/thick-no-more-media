# Ruby, the Neurospicy Chilli

Thick No More's mascot. Ruby is a female red chilli with yellow over-ear podcast headphones, a mic boom and yellow trainers. She makes daily 25-30 second vertical videos.

## Files
- `ruby_character.py`: draws Ruby as SVG. `ruby_svg(mouth, blink, tilt, expr, pose, shoes)`. expr: happy, thinking, concerned, surprised, cheeky. pose: wave, point, hips.
- `make_video.py`: builds the video from an episode JSON (see `episodes/`). Ruby zooms in, skids, talks with word-by-word captions above her head (hook on screen from frame 1), then zooms off. Lines with `say` use the cloned voice; lines with `clip` use real recordings.
- Voice files (Jay's wife's real recordings plus `ref.wav`, the reference for the voice clone) are NOT in this repo, because it is public. They live in a private location; put them in `ruby/voice/` before building. Never commit them here.
- `fact-bank.md`: checked facts with sources. `hooks.md`: hooks written from them. `queue.md`: what to post next.

## Real voice clips (in voice/)
clip-hiya, clip-the-lot, clip-get-spicy, clip-stories-link-in-bio, clip-ruby-from-tnm ("I'm Ruby from Thick No More, the Neurospicy Podcast"), clip-follow, clip-see-you-tomorrow, clip-love-this-one, clip-wait-what, clip-heres-a-thought, clip-its-tough, clip-myth-bust, clip-parents-evening, clip-quick-brown-fox, clip-talk-to-school-gp ("Talk to your child's school or have a chat with your GP."), clip-every-child, clip-thanks-share.

## Build (cloud session)
```
cd ruby
npm install @fontsource/anton @fontsource/montserrat
pip install --break-system-packages -q chatterbox-tts   # needs huggingface.co and *.hf.co allowed; a few minutes
# copy the private voice files into ruby/voice/
python3 make_video.py episodes/<episode>.json /tmp/out.mp4
```
The voice clone takes about 1 minute per 8 seconds of speech on CPU. Keep episodes at 25-30 seconds: about 5 short `say` lines, then `clip-talk-to-school-gp` (or a similar signpost) and `clip-ruby-from-tnm` as the sign-off. No "hiya" intro: the hook must be first.

## Episode rules
- The hook (10 words or fewer) is on screen from frame 1, and the first spoken line says it.
- Every claim comes from fact-bank.md or a re-checked source. Use "can" and "some". Never diagnose. Signpost to school, SENCO or GP.
- `source` names the source shown on screen.
- Write "ADHD" in text; the builder makes the voice say A-D-H-D.
