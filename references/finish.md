# Timeline, subtitles, revisions and delivery

- **Facts it rests on**: the length of the picture is set by the sound (Fact 7), so the voice master and the cue sheet are the clock. Picture, sound and subtitles arrive together (Fact 1), so long lines are split by sense group. The maker cannot see what they left out (Fact 9), so after technical verification you still watch, listen, and go through the acceptance checklist item by item. Faults that exist only in time were checked at an earlier step, the first where they exist (Fact 8), so the finished film is checked only for whether it was put together as decided, and then watched once from the start. Sessions break off (Fact 10), so every version and every before-and-after comparison is kept.
- **What it makes**: the timeline `work/timeline.json`, the picture with text, the muxed finished film, the cover, the verification report, and `release/readme.md`.
- **What counts as done**: technical verification, the check that the mux follows what was decided, and this film's acceptance checklist all pass; the film has been watched once from the start; the release has been audited. Anything whose real output nobody has looked at stays marked `unchecked`, and while anything is unchecked, do not say everything passed.
- **Hard constraints**: cut points and subtitles are calculated from the chosen voice master (Fact 7); subtitles say what is spoken, and text does not cover what the shot is there to show (Fact 1); the size and frame rate are the ones the user decided, where they did (the Premise); no version is overwritten (Fact 10); nothing is reported as watched, heard or approved that was not (Fact 9).

The layout dimensions are defaults from one film (observed). For type size and typeface see the file for this film's language; for Chinese it is [Chinese](lang-zh.md). The encoding is the scripts' default behaviour.

**The default delivery spec**: 1920×1080, 24 fps, 16:9 (convention). The maker states it when handing over the sample scene, and the user may change it there; see "Test before batching" in [Still illustration](picture-stills.md). If they have not, go on with it and say at delivery that it is the default and not their decision.

## From the voice master down to frames

1. Use the chosen voice master and `cues.json` as the clock. Lay out the timeline to the spec above. For a film whose camera moves, set the frame rate by the fastest push in, pull out or pan in the whole film: measure how many pixels the picture shifts between two neighbouring frames, and if you can see it stutter, slow the move or propose a higher frame rate (figures are on the tools page in personal settings). An existing film keeps its approved dimensions, clock, rhythm and layout. Record the difference between the voice master's zero point and the first picture as `offset`, in seconds. Calculate `round((seconds + offset) × fps)` independently for every sound boundary, so that rounding errors do not accumulate line by line. Leave enough tail at the end. When the sound already includes the opening sequence, use zero offset.
2. Going by line numbers, leave time for actions and reactions. By default cut between breaths. In one film, where a gun is handed over, the previous line ends at 211.84 seconds, the cut comes at 212.000 seconds, and the next line starts at 212.255 seconds. Keep the verb, the landing point and the new information distinct. A change between wide and close needs a cause.
3. `work/timeline.json` stores continuous frame intervals, `a` inclusive and `b` exclusive. When an outside source gives 745–812 with both ends included, convert it to `[745,813)`. `chapters` and `shots` cover continuously from 0 to `frames`. In a new project the `path` in `shots` is always relative to the project root.
   - `voiceA/voiceB` are video seconds including the opening sequence: cue sheet seconds plus `offset`. They say when the voice sounds. `a/b` in `subs` say when the subtitle is on screen. The two are separate: the example gives them the same start and end, but a subtitle may come up a few frames early or stay a few frames longer. Character introduction cards are timed independently too.
   - Everything the audience will read is in the film language: `label`, `name` and `role` in `cast`, `tag` and `line`. `who` is not shown; it is the speaker's name exactly as in the voice script. `tag` is the credit on the subtitle: for narration write the word for narration, for dialogue the speaker's name, and where the voice script has a `tag`, append it, such as `Raymond · off-screen` in an English film.
   - `film.py` reads the dimensions, the frame rate, `offset`, chapter names, shot numbers and the frame intervals; of `cast` and `subs` it checks only that the times fit the film and that no `i` is repeated. `sheet.py cuts` reads the cuts, the lines and, unless `--movie` is given, the image in `path`; `sheet.py board` takes its images from the Base image column of the shot list instead. `cast` and the subtitle text are there for this film's own render project: fetching images by frame and overlaying subtitles and cards are all done there, and the skill does not ship a renderer.

The example carries on from the voice master in [Recording and assembling the voice master](voice.md): the same three lines and the same speaker, one second of opening sequence before the sound, 24 frames a second. Both cuts fall in the gap between two lines.

```json
{
 "width":1920,"height":1080,"fps":24,"frames":264,"offset":1,
 "chapters":[{"a":0,"b":264,"label":"第一部·一　车站"}],
 "shots":[{"id":1,"a":0,"b":79,"path":"work/art/01.png"},{"id":2,"a":79,"b":155,"path":"work/art/02.png"},{"id":3,"a":155,"b":264,"path":"work/art/03.png"}],
 "cast":[{"a":24,"b":76,"name":"林安","role":"站长的儿子"}],
 "subs":[
  {"i":1,"a":34,"b":76,"voiceA":1.43,"voiceB":3.16,"who":"Lin An","tag":"自述","line":"那天，雨刚停。"},
  {"i":2,"a":83,"b":144,"voiceA":3.45,"voiceB":6.01,"who":"Lin An","tag":"自述","line":"车站里，只剩下我们两个人。"},
  {"i":3,"a":166,"b":228,"voiceA":6.92,"voiceB":9.52,"who":"Lin An","tag":"自述","line":"末班车还要等四十分钟。"}]
}
```

In English, the chapter label is "Part One · I  The Station", the card reads "Lin An, the stationmaster's son", and the credit is "narration".

## Compositing the picture with text

Use the project's existing compositing tool, or generate a frame-by-frame render project for this film that can be run again. A new project keeps asset paths, the frame table, typefaces, motion and versions in this book's folder. For shots staged in layers, the staging file and the layer desk are described under "Where each decision is made" in [Motion](picture-motion.md). First make short tests of the opening, complex dialogue, a dark scene and a day-to-night transition, then render the whole film.

- Pick the shot by frame number, with `u=(f-a)/max(1,b-a-1)`. Crop directly from the original resolution to the output frame, and control the maximum crop. Composite in this order: base image, people and action, lighting or memory layer, gradient, chapter names and character introduction cards, dialogue and narration. Day and night changes act only on the scene layer. Shadows follow the character's movement. By default give a new character a closer shot first, where the face can be recognised (Fact 1), with their name and relation on the character introduction card.
- By default voice-over goes at the bottom, and a character's lines on the speaker's side with a credit, so that the eye knows at once who speaks (Fact 1); off-screen lines are marked separately. Decide the card position shot by shot, clear of eyes, hands, key objects and other text. Split long lines by sense group. Measure the spacing between chapter number and title by the actual glyph edges. Look at phone size first, then at original size.
- Starting values for 1080p (observed on one film; a picture with a dark or plain lower edge may need no gradient): the visible gap between chapter number and chapter name is 34 px; for the type size and typeface of narration see the file for this film's language. A shot containing narration keeps a fixed 212 px gradient at the bottom for the whole shot, 44% at its darkest, and only the text fades in and out line by line. Shots with dialogue only do not get this underlay. Lighten it locally where it meets an important object.
- Use this film's renderer to output a continuous lossless frame sequence or a high-quality picture with text. You can encode a composited sRGB frame sequence starting from 0 into an intermediate file. Check the actual colour management and BT.709 conversion, and avoid converting twice. The example below assumes full-range RGB high-definition finished frames; adjust the colour conversion to the actual input.

```sh
ffmpeg -nostdin -v error -framerate 24 -start_number 0 -i "$P/work/frames/%06d.png" \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p" -colorspace bt709 \
  -c:v libx264 -crf 0 -preset veryfast -an "$P/work/picture-v01.mp4"
```

## Mux and check

`film.py mux` takes a picture that already has its text composited. Following the timeline, it delays the sound by `offset` and pads silence before and after it, embeds chapter names and encodes the audio. The normal mode uses H.264 yuv420p, CRF 15, no B-frames, and forces a keyframe at the start of every shot. The script is meant for whole-number frame rates and one main audio track. If you are only replacing the sound, and have confirmed that the picture duration and all cut points are unchanged, add `--copy-video`; in that case `--picture` must point to the previous verified finished film and not to the lossless intermediate, the output and the report get new names, and the video packets are checked against the original picture. When a recording gets longer, re-lay the affected interval first, and check every later chapter point, lines spoken on camera and the ending.

```sh
F="$S/scripts/film.py"
L="$P/work/timeline.json"
M="$P/work/voice/mix/v01"    # assembly folder of the current version
python3 -B "$F" --plan "$L" --report "$P/work/verify-v01.json" mux \
  --picture "$P/work/picture-v01.mp4" --audio "$M/master.wav" --out "$P/release/versions/film-v01.mp4"
```

First verify the output parameters, decoding, timestamps, keyframes, chapter points and audio track length, then watch and listen in the order below. Verification covers the file, not the sense: whether voice, picture and subtitles arrive together has to be watched and heard.

- Look at frames on local contact sheets, only the current small group, chapter by chapter. The full commands are in SKILL.md; `film` and `zoom` need `--plan` and `--movie`; `zoom --shots 7 --frame a` (or `b`, `mid`) gives a single frame of one shot. `film` with `--points three --shots 1-10` gives the first, middle and last frame of each shot in a chapter, each kept two or three frames clear of the ends. `zoom --shots 6,13` enlarges the few shots you doubt. For the frames on either side of each cut, use `cuts --movie`; add `--shots` to see only the cuts leading into certain shots. If the movie and the timeline differ in length by more than a second, the command stops, because it would be taking frames from the wrong version; add `--allow-mismatch` only when you know why they differ. The images are in `work/log/sheets/`, in a new folder each time; a name you give with `--name` is never overwritten. Check against the design tables and the scene list, not from memory. Then go through `work/accept.csv` item by item and write the results back into the table; leave `unchecked` where nobody has looked at the real output. Check people's ages and hands, left and right for props, inside and outside of rooms, time of day, stable text and gradients. Compare sharpness against the same area of the original image.
- Listen to the opening and the ending, continuous dialogue, the loudest and quietest places, and the cut points. Check letter spacing, line breaks and covering on a computer and on a narrow screen. Re-review of an existing video covers the whole film or the range the user specified. A full listen-through must check the sound as actually muxed, and results for the voice master and for the AAC are recorded separately.
- For a picture-only revision, first mark the frames and areas allowed to change. Keep the old base image and the original audio track, redo locally at boundaries that can be decoded independently, and reuse the other encoded packets. Compare the previous shot, the changed shot and the next one before and after. When a revision crosses a GOP or re-encodes the whole film, the packets may not be identical. When subtitles change across the whole film, compare only the whole audio track, the chapter points and the video timecode. Add `--ranges` only when you are naming a range that may change; it needs `--before`, and both ends are included here.

```sh
python3 -B "$F" --plan "$L" --report "$P/work/swap-check-v02.json" check "$NEW" \
  --before "$OLD" --ranges 745-812,1872-2151
```

`check` compares the file with the timeline and decodes it in full. With `--before` it also compares packet times and the digests of the audio packets with the old version, and with `--ranges` the digests of the picture packets too. `--before` is for revisions where the audio track stays unchanged. Without `--ranges` it does not compare the picture bytes. Check the content and the position in time and space of external subtitles, character cards and dialogue boxes separately. When it fails, report the differences as they are.

## Three checks on the finished film

Because the later a change, the more it costs (Fact 8), faults that exist only in time are checked at the step where they first exist: whether one voice is steady, on the voice master ("Listen to the voice master once from start to end" in [Recording and assembling the voice master](voice.md)); whether the picture has arrived when the words do, and whether two shots join, at picture lock ("Lock picture to the voice master" in [Scene design and storyboard](storyboard.md)); motion and text, in the sample scene ("Test before batching" in [Still illustration](picture-stills.md)). Left until the finished film, each fault found meant issuing the whole film again (observed). So three checks remain here.

| What to check | How to check |
| --- | --- |
| Was it put together as decided? | Compare about ten subtitles with the voice script. Go through the contact sheets for subtitles covering faces, hands or key objects. Are the ending and the closing titles there? Are the size and frame rate the ones decided at the sample scene? Then make cut strips from the finished film with `sheet.py cuts --movie`: look at whether each subtitle is the line spoken at that moment, and whether a crop has cut out something the words name |
| Watched once from the start, as the audience would | Ask the user to watch it on a phone at normal speed: whether the rhythm is tiring and whether it is understood in one viewing show only when it is watched through, and only the user can judge them (the Premise). |
| The places that were changed | After each revision, compare before and after on the stretch that was touched, using the check from the step where it belongs: for a new recording, listen again to those lines and the ones around them; for a new image or a moved cut, make new cut strips for those shots and for the shot after each |

- **The order at the end.** The maker's two checks, the first and the third; the cover candidates; the release audit, which is given the film and the covers; then the handover, at which the user watches the film and picks the cover. Nothing waits on the second check: the delivery note says whether it has happened.
- **A re-issue that changes a few shots** is cleared by the third check, since the rest was already audited. By default run the release audit again only when facts changed or a large part was remade; see "When to send" in [Independent audit](audit.md).
- If an earlier check was not done, go back and do it at its own step, or leave it `unchecked` in the acceptance checklist; a quick pass here does not replace it.
- Measure whatever can be measured: displacement between neighbouring frames, loudness line by line. The methods tried are on the tools page in personal settings. Measured is not watched or heard; report them separately.

## The cover

The cover is seen before the film, usually shrunk to one small tile, and its shape differs from the film's. So by default paint it as a new image and do not crop it out of the film, unless the user brings or names the image they want; the technique block and the style sources stay this film's own (Fact 5, Fact 6). Make it after the maker's two checks and before the release audit, which looks at both: if the film changes, the cover usually has to change with it (Fact 8).

1. **Choose one moment.** By default take two or three candidates from the shot list. A stranger should see at a glance who this is and what they are doing. If the film rests on a reveal, do not paint the reveal. If the user names a shot, use that shot.
2. **Write the image brief** and keep it as `work/cover/brief.md`. Use this film's technique block as it stands, attach the same style sources, and add the approved image of that shot and the character design images. Write three things a brief for the film does not have:
   - Reframe for the cover's shape. Do not carry over the proportions of the film frame.
   - Make the main character's face, or the action, large enough to be recognised at the size of a postage stamp.
   - Leave a clean empty area for the title, and give its position as percentages of the width and height. State in the constraints that this is a painting with no text.
3. **By default make two or three and ask the user to choose**, because taste is theirs (the Premise). Do not show one in which face, hair, cloth and tabletop carry the same grain; make it again.
4. **Set the text by program.** The title and the credit for the source go into the empty area, the same way text is put on the film (see "Compositing the picture with text"). Do not let the image tool draw text. Check the title and the author's name against the source.
5. **Look at it small, once.** Shrink it to 200 pixels wide (convention), about one tile in a list on a phone. Is the person still recognisable? Can the title be read?
6. **It goes to the release audit together with the film, for facts only.** Does what is painted agree with the source, and is the text right? Cover audits have stopped an error of fact before (observed).

By default the cover is portrait, 3:4, 1080 × 1440, with no landscape version (setting: Cover format) (observed: every cover made so far was this size). If the film is to go on a landscape video platform, add a 16:9 cover, reframed again and not cropped from the portrait one. The chosen cover is `release/cover.png`. The painting without text, the program that sets the text and the brief stay in `work/cover/`.

## Delivery

The delivery folder is divided into `release/` and `work/`. `release/` is for people to open. Its top level holds three things with fixed names:

| File | What it is |
| --- | --- |
| `<project>.mp4` | The version to watch now. `<project>` is the name of the project folder. It is byte for byte the same as the latest version in `versions/` that passed |
| `cover.png` | The cover. A landscape one, if there is one, is `cover-wide.png` |
| `readme.md` | Which version to watch, the source material, how to remake it, what was changed, the check results and the remaining problems |

- Each version of the film is one file in `release/versions/` and is never overwritten. A new version is copied to `<project>.mp4` only after it has passed the maker's two checks and either the release audit or, for a re-issue that changes a few shots, the before-and-after comparison; `readme.md` says which, and whether the user has watched it.
- **Choices made on the user's behalf.** When the user said to go straight to the finished film, `readme.md` lists every gate choice in one place: what was chosen, why, what changing it would cost, and whether the user has seen it yet. They can overturn any of them.
- A player, separate subtitles, or the film and cover packed into one archive are added only if the user asks. With a burned-in version, avoid having subtitles of the same name overlaid automatically.
- **A copy somewhere else.** By default the finished film stays only in `release/` (setting: Finished film copy). At the first delivery, ask once whether the user wants a copy placed elsewhere, such as a video folder, and record the place. From then on copy `<project>.mp4` and `cover.png` there at each delivery; the files in `release/` stay. A folder that uploads what is put in it, a synced drive for one, sends the film out: the place may be recorded, but each copy into it is asked in person like any other sending out. This is the only place outside the project root that is written to.
- `work/` keeps the original images, voice script, actor cards, takes and picks, WAV files, timecodes, render project, revision records, before-and-after images and verification.
