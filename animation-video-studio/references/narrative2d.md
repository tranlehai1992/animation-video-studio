# Shared 2D narrative starter (05–07)
Mode 05 sitcom / 06 emotional POV / 07 suspense: same 2D rig and shot rasterizer. The mode selects a creative workflow, not a separate engine. Sample files are generic scenes and only smoke/illustration. Write an actual new story, generate original props and drawings when needed; this is not automatic one-click video creation from text.

## Test
    python3 scripts/smoke.py --mode 05 --out work/smoke-05 --frames 30
    python3 scripts/render_narrative.py --mode 06 --storyboard assets/narrative2d/storyboards/06-pov-emotional.json --out work/demo-06 --silent-preview --width 360 --height 640

Full render is 720x1280 by default. Silent samples show a MẪU CÂM stamp. No copyrighted song, meme audio or real speaker voice included.

## Storyboard schema
One JSON list of shots, each has safe unique ASCII id, text, speaker, bg, cast, props, and optional camera.
- For a narration read, make an authorized WAV per id. Lead/tail seconds optional. For silent action use empty text and positive hold in seconds. preview_seconds is ONLY for visual demos.
- bg: home, office, office-dark, desk, desk-dark. Expand art.py for new settings.
- cast: [{ "name":"An", "x":360, "y":925, "h":600, "pose":"rest", "emotion":"neutral", "look":0 }]. Name An/Bình/Lan are generic cast; set own template and identity. Coordinates design 720x1280. Keep relative heights across comparable shots. Optional to:[x,y], move:[0.15,0.85] normalized time range. Pose rest/carry/point/question/hip/laugh/walk/sleep etc as in rig.py; optional orientation:"lying" & lying_width when full-body lying. Reclining person requires surface geometry and correct contact, not generic hovering.
- props: {kind,x,y,w,value,label,to,move,visible_from,visible_until}; sample kinds cookie, cookiejar, letter, umbrella, box, key. Create more exact original props; animate contact with actor hands or room.
- camera: {push:0.06,center:[360,650]}. Fractional inverse affine, ease curve; captions drawn after camera. Use sparingly.
- Art.py includes short chunk captions tied to measured voice; refine timing using transcript alignment if needed. Customize style while preserving safe areas.

## Actual narrated project
Generate or provide PCM16 mono 48k WAVs per shot.

    # Optional, under approved voice/model terms; private voice map:
    # .venv/bin/python scripts/tts_vietnamese.py beats.json work/voice --voice-map private-voices.json
    python3 scripts/build_timeline.py beats.json work/voice work
    # Prepare cues.json with absolute frame anchors from picture lock.
    python3 scripts/mix_sound.py work/timeline.json work/voice.wav cues.json work/audio
    ffmpeg -y -i work/audio/mix.wav -af loudnorm=I=-17:TP=-1.5:LRA=7 -ar 48000 -ac 2 -c:a pcm_s16le work/mix-final.wav
    python3 scripts/render_narrative.py --mode 05 --timeline work/timeline.json --audio work/mix-final.wav --out work/final

For a single narrator, choose --voice authorized-preset or supply the WAVs; multiple voices use the private map. Scripts reject missing audio for final and gaps or out-of-sync timelines. Use cache out folder for resumable per-shot segments; shot signatures include artwork/rig/font and exact JSON, so content changes invalidate stale shots. Native 30fps, correct frame PTS, full MP4 decode. Verify motion and listen before final delivery.
