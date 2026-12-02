# Production audio and creative quality gate
V1 is the baseline, not disposable infrastructure. Its approved reference voice is Charon, with per-scene WAVs and Whisper alignment. The exact model ID used for the committed audio is not recorded in the retrieved manifest. Confirm it before trying a different model. Preserve the original WAVs.

## Production path
1. Use v2/narration_charon_manifest.json to generate the exact revised text using the original Gemini voice and direction. Do not read directions aloud. Keep one consistent instructor voice. Change expression for quoted examples, not the speaker identity unless editorially approved.
2. Compare a 20–30 second identical passage against the committed V1 WAV. Listen for prosody, pauses, articulation, names, numerical pronunciation, warmth and level. Have the creative editor approve the sample before batch synthesis.
3. Generate scene WAVs with stable IDs and script hashes. Never reuse audio with different spoken words. Treat eSpeak as scratch-only; no silent fallback.
4. Run Whisper alignment and inspect unmatched words. Review all numbers, policy terms and proper nouns against the script; a good WER cannot excuse a reversed claim.
5. Derive shot/caption timings from speech, rather than stretching speech to arbitrary visual beats. Retain pauses when the audience needs to process the example. Use V1 HyperFrames implementation as the production baseline and adapt V2 creative directions to its timeline.
6. Start with clean voice. Add only purposeful original/licensed sound after the narration-only cut is approved; normalize delivery consistently and check on phone speakers. Do not make a continuous music bed a default.
7. Compare V1 and V2 final cuts side by side, with human reviewers for voice, pacing, visual meaning and instructional value. Release only if the upgraded cut is judged at least as good as V1 on audio and stronger on learning.

## Current status
The five locally rendered V2 MP4s are scratch editorial cuts, not final masters. eSpeak generated the narration and captions were estimated, unlike V1's Whisper word-aligned audio. Structural tests passing does not imply release readiness. New Charon synthesis and human audio review are blocked on a valid provider connection; do not claim they occurred.
