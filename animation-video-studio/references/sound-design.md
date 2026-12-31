# Sound design for animation / Foley
The object and story matter more than cue count. For a new episode, watch picture lock and spot actual start/contact/finish frames; cue sheet records start frame, duration, source, purpose, fade, level/pan. Carry same prop/action across a cut: play a continuous motor/fabric/room sound across adjoining shots, shape pitch/volume with motion, do not crop at every edit. Reserve short impact for a contact; let natural tail finish. Keep silence before payoff where appropriate. Use licensed recordings with source/license record, or original non-musical synthesis. For a brand ringtone or popular meme, establish rights and use only authorized non-musical material; reproduce neither copyrighted tunes nor song hooks. Free download is not license for public distribution. Do not bundle user audio or reference recordings in public skill.

## Mix
Separate dry dialogue, room ambience, continuous sources (fan, alarm), movement/contact Foley, punctuation. Phrase-level soft ducking instead of aggressive syllable-to-syllable pumping. Check voice over alarms, comfort on phone speakers, loudness near -16 to -18 LUFS with headroom -1 dBTP. Match onset to video; let J/L transitions carry same physical source between cameras. No need to make every scene noisy. A brief meaningful reaction after punchline works better than forced laugh track; original expressive voice or licensed laugh if it suits. Never mask words.

## Frame cue mixer example
    [
      {"frame":0,"kind":"ambience","seconds":8,"role":"ambience","gain_db":-42,"fade_in":0.15,"fade_out":0.3},
      {"frame":30,"kind":"alarm","seconds":2.8,"role":"continuous","gain_db":-13,"pan":0.1,"fade_in":0.03,"fade_out":0.1},
      {"frame":114,"kind":"impact","seconds":0.32,"role":"foley","gain_db":-16},
      {"frame":195,"file":"permitted.wav","seconds":0.5,"role":"punctuation","gain_db":-17}
    ]

Replace frame numbers/durations with actual production timeline; optional file cue only for a local authorized PCM16 48k WAV. Script includes nonmusical synth ambience, cloth, impact, motor, alarm, rim (original, not brand sound). It writes separated WAV stems and mix. Does not auto-detect actions; create precise physical spot cues. Validate loudness after mix. For 15s motor source, one long cue not 20 short beeps. Sound across shots must fade/change naturally, not stop just because of camera cut.

## Technical/emotional checks
Compare 200ms before/after cuts where same source continues; inspect loudness jumps and unintended silence, confirm final joke starts after final words and reaction corresponds to acting. If synthesized laugh sounds flat, use licensed real laughter or omit instead of adding unrelated sounds. Check duration and fade before end; never rely on numeric level alone.

## Practice references
- https://www.adobe.com/creativecloud/video/discover/foley-sound-effects.html
- https://helpx.adobe.com/premiere/desktop/add-audio-effects/apply-audio-transitions/audio-crossfade-transitions.html
- https://helpx.adobe.com/premiere/desktop/edit-projects/trim-clips/perform-j-cuts-and-l-cuts.html
- https://blog.prosoundeffects.com/the-art-of-sonic-storytelling-video
- https://blog.prosoundeffects.com/how-to-tell-stories-with-sound-in-film-and-games
