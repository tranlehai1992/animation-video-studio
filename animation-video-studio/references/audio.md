# Voice, sound and measured timeline
Prefer a voice the recipient selected. For Vietnamese, VieNeu-TTS (https://github.com/pnnbao97/VieNeu-TTS) was used successfully with ONNX CPU and built-in Hải Đăng preset. It is optional: check current package/model terms, availability, and whether the preset is authorized for intended use, or use an available authorized voice tool. No audio, model weight, voice seed/sample, or credential is included. Never clone a person's voice without their consent.

Example (Linux, fresh environment, only where installing dependencies is permitted):
```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'vieneu==3.9.2' socksio
.venv/bin/python scripts/tts_vietnamese.py beats.json work/voice --voice 'Hải Đăng'
python3 scripts/build_timeline.py beats.json work/voice work --fps 30
```
The pinned version reflects a successful prior environment, not a guarantee every machine can download the model. Set HF_HOME to a task-local cache; don't bundle weights. If installing is blocked, render speech with a supported tool or accepted audio upload. Normalize each file first using ffmpeg -i input -ac 1 -ar 48000 -c:a pcm_s16le output.wav. Inspect pronunciation: Vietnamese tones, short interjections (Ủa vs ùa), dates, English names (Wi-Fi, snack, GA4). Preserve the printed caption, optionally adjust phonetic speech text. Listen to each new voice before full rendering. A volume boost cannot fix a wrong tonal contour; use better synthesis or a precise pitch correction on the sample and compare.
Use real sample lengths from build_timeline.py. Audio tracks: dry voice; effects on actions (doors, motion, footsteps); optional original background music. If available use Sound for original music; never fetch or recreate protected music. Avoid loud musical hooks/accents under voice. Aim around -16 to -18 LUFS integrated with peaks safely below -1 dBTP, test phone playback. Leave natural pauses; keep audio with exact frame timeline, do not arbitrarily stretch.
