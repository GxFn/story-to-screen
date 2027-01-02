# Motion: how a film of stills moves

- **Facts it rests on**: only what can be seen and heard is on screen (Fact 3), and one still holds a state, not a process; the audience takes in very little at once (Fact 1), so whatever moves is what they look at; the model does not remember the previous image (Fact 5), so two images drawn separately never line up exactly; the later a change, the more it costs (Fact 8), and what has to move decides how an image is drawn.
- **What it makes**: the film's motion plan, the Motion column of the shot list, and the layers and staging the moving shots need.
- **What counts as done**: the user has decided how much the film moves; every moving shot names its means and what changes in it; every camera move has the one reason its kind stands for; whatever moves inside the picture is a thing that moves on its own, or else an action whose clip was put beside the same shot in stills and kept: by the user, or by the maker on their behalf when they said to go straight to the finished film.
- **Hard constraints**: people, spaces and object states stay the same through a move (Facts 4 and 5); nothing moves that takes the eye off what the shot must show (Fact 1); how much the film moves, and whether an action stays animated, is the user's, who may leave it to the maker (the Premise); an image is sent to an outside service only when the user has agreed that time. The rest of this file is defaults.

Everything in this file was found by trying (observed), most of it on trials of 17 and 18 seconds, except the table of what each camera move says, which is film convention. None of it is derived from the facts, and each means says what it was tried on, so a better tool may overturn any of it (Fact 11). One finding comes from a whole finished film and outranks the trials: "What may move inside the picture" below. Where each piece comes from is in [Basis for the method](basis.md).

## What motion is for

Because whatever moves is what the audience looks at (Fact 1), a move has to serve one of two uses, or it is left out:

- **To show a change.** Something appears, goes, opens, is touched, grows old. One still cannot hold it.
- **To say where to look and how far away things are.** Things at different distances pass at different speeds; a figure crossing in front hides and then reveals; focus goes from one face to another.

The end of a move is new information or the place where the feeling lands. A still shot among moving ones reads as a held breath, so stillness is also a choice: the quietest place in the film does not move.

## What each camera move says

Once the camera moves, the audience waits for where it stops, and reads the kind of move as a statement. So by default each kind is used for the one thing it says, a shot makes one move, and the reason goes in Motion after the arrow (film convention, not tested on these films).

| Move | What it tells the audience | In a film of stills | In generated video |
| --- | --- | --- | --- |
| Fixed | What happens inside the frame happens by itself | `static` | Has to be asked for and checked |
| Push in | This is becoming what matters | `frame` | A move inside the clip |
| Pull out | This is the situation the person was in all along | `frame`, from a closer start | A move inside the clip |
| Pan, or travel sideways | From this to that; the two are connected | `frame` across one image; `scroll` when the place goes by | A move inside the clip |
| Follow | We stay with this person | Not possible on one still; cut to the next still | A move inside the clip |
| Shift of focus | Now look at that one; we have not moved | One image drawn sharp throughout, with a program loosening one part and then the other (`effect`); or two stills from one camera, joined by a cut | A move inside the clip |

- **Choose the move from what it says, and not from wanting the shot to move.** A push on a shot where nothing is becoming more important promises something that does not arrive.
- **A pull out ends on the situation.** It needs a wider image than the start shows, so decide it at the rough board and paint for the widest frame.
- **A shift of focus says what a pan says and stays where it is.** It suits two people held in one frame when the turn passes from one to the other. As two stills it is a pair from one camera and counts as one shot. Neither way of doing it has been tried on a film here.
- **A zoom is not listed apart from a push.** On one still both enlarge the same image and cannot be told apart. Telling them apart takes `layers` or generated video, and nothing here has tried that.
- **Fixed is a choice, and it is written.** The quietest place in the film is fixed, and so is a shot where the action itself must be watched: a camera that moves while a hand does something small takes the eye off the hand.
- Which size the move starts and ends on belongs to shot design; see "Shot design" in [Scene design and storyboard](storyboard.md).

## What may move inside the picture

**A still is taken as a held moment, and nobody asks it to move. Once one part of it moves, the audience looks for whatever would have to move with it, and whatever does not follow looks stuck.** The first half is how every film of stills is watched. The second is the maker's reading of what one user said about one finished film, on two occasions (observed).

On that film 39 of 107 shots moved inside the picture. Each was built the way this file describes and passed its checks. The user first said that the local movements all looked wrong and should be done only where one fits especially well. Looking again, the user drew the line: grass and trees moving, the dogs moving, and people's eyeballs were fine; a hand pushing a door, a hand holding a thing and a mouth moving looked wrong. The default below rests on that: one viewer's reaction to one film, made with a tool that moved parts only, a hand cut out whole with no knuckles. A tool that moves the whole body changes the case (Fact 11).

The line does not run between the means. The eyes and the mouth were both `overlay`; the dogs and the hands were both `layers`. It runs between what moved:

| | What it is | On that film | By default |
| --- | --- | --- | --- |
| A thing that moves on its own | In life it can move while everything attached to it stays as it is | Grass pressed down by wind; two dogs sinking together below the grass; a door swinging open whole; eyes turning in a face that holds | May move, as much as the plan sets |
| An action a body performs | In life the rest of the body, the thing it touches, or the voice has to move with it | A palm pushing a door; two fingers turning a key; money handed over; the corners of a mouth drawing in | Shown by a cut between two stills (setting: Action animation) |

Put three questions to anything that is to move inside a shot. One yes makes it an action a body performs:

1. **Does anything attached have to move with it?** A hand brings the wrist, the arm, the shoulder and the weight. An eye brings nothing: it is the one part of a person that moves while the rest is honestly still.
2. **Is it pushing, holding, turning or handing over something?** Then two things have to answer each other, and a hand cut out as one piece has no finger joints to answer with.
3. **Does it have to match the voice?** A mouth changes shape sound by sound, and a mismatch there is seen at once.

- **What moves on its own.** Wind in grass, leaves and cloth that hangs free; rain, snow, smoke, steam, flame, water; light and shadow; a whole animal or a whole object; a door or a curtain already set going; the eyes. The user has seen only the four in the table. The rest are placed by the three questions and have been shown to nobody; a tear running and a strand of hair settling were in that film too, and were not mentioned either way. Run a fit test for a kind this film has not used.
- **By default an action is shown by a cut** (setting: Action animation). Two stills from one camera with one thing changed, the second arriving on the sound or the word that goes with it; write "same camera as shot N, only … changed" in Link from previous. A hand at a door is a still at the moment of contact, or two stills, before and after. A change in a face is a new still; only the eyes may slide in the old one.
- **An action can be animated where the user names a place, or where the maker proposes one.** By default there are at most three such places in a film, from the moments the plan names as its largest; this is part of the same setting. Propose a place when the tool at hand can move the whole body, with its contact and its weight. Test it first at normal speed by the three questions: does the rest of the body move with it, does what it touches respond, does the voice match? Then show the user the clip beside the same shot in stills, at the sample scene, as a proposal. It goes into the film if the user, having watched both, keeps the moving one; one place kept does not allow another. Under "go straight to the finished film" the maker chooses and records it. A generated clip of the whole shot is one such tool, and this skill has no method for it yet.
- **A thing that moves on its own still needs a reason**, one of the two in "What motion is for". Grass that sways in every exterior is a loop and tells the audience nothing.
- **When the three questions do not settle it, by default treat it as an action.**
- **Checks that count pixels and frames say a move was built cleanly, not that it belongs.** Every move the user called wrong had passed them.
- If the user has said, in the plan or since, that this film should move more or less, the film follows them; record their words, and do not ask again.

## Seven means, cheapest first

| Means | What moves | What has to be drawn beyond one image | Tried on |
| --- | --- | --- | --- |
| `frame` | The framing: a push in, a pull out, a pan across one image | Nothing; the image needs margin | Several finished films |
| `effect` | What a program adds to one image: fading colour, shifting light, growing cracks, and by extension wind, steam, flicker | Nothing | One trial, ten years of ageing on one painting; 7 shots of the finished film in the section above |
| `overlay` | One layer over an unchanged base: eyelines, a shadow, a light, one thing that appears or is gone | One small layer, or the same image edited in one place | One trial, two panels; 18 shots of that film |
| `scroll` | A long image passing behind a fixed foreground, with near, middle and far each at its own speed | One long image in about five layers | One trial; the bus window in an 18-second sample |
| `layers` | People, props, hands and scenery drawn apart and staged: an arm reaches, a coat slips, someone passes in front, focus changes | Four images or more for a shot | Two samples, 17 and 18 seconds; 14 shots of that film |
| `frames` | A performance drawn pose by pose: fingers, a mouth, a look | About a dozen drawings for five seconds | Discussed, never made |
| `video` | Generated video between two stills | The two stills | Nine short clips from one tool, none used in a film |

By default take the lowest means that shows what has to move. The notes below say how each is done and where it broke.

### `frame`

- Paint wider than the frame. One film's working figures: paint 3840 × 2160, start on the middle 3200 × 1800, which leaves 320 pixels at each side and 180 above and below. "Push 8%" means scale 1.00 to 1.08; "pan 6%" means 6% of the picture's width. Check all four edges at the largest move.
- Subtitles and cards keep their size while the picture is pushed.
- For a long move, take one frame per second, join them and check the whole path, not only the two ends.
- By default do not use moves in the same direction at the same speed for three shots in a row. That reads as a slide show.

### `effect`

- The program reads one image and nothing else. Give it a fixed random seed, so that a crack grows along the same path every time; the change then joins up in both directions and can be stopped anywhere.
- Use it for time passing inside a shot. When time has changed the meaning, such as five years later, by default cut hard to a redrawn image. Two drawn images of the same thing differed by 0 to 2 pixels at the eyes and about 4 at the shoulder line (observed), a jump in a dissolve.
- Stop before the picture stops being readable: at the end of the ageing trial the far hills had almost gone.
- Wind, steam and flicker belong here but have not been tried as loops. Run a fit test first.

### `overlay`

- The base image does not change: people, poses and camera stay where they are. Add one layer of eyelines, light or shadow. In the trial the fixed areas were compared pixel by pixel and came to zero difference, after light and strokes that had spilt over were pulled back (the first measurement found 23,319 changed pixels in areas meant to be fixed).
- For a thing that appears or is gone, make the second still by editing the first so that only that thing differs, and write "same camera as shot N, only … changed" in Link from previous. A dissolve between these two is safe, because nothing else moved.
- The two stills joined by a cut are the default way to show a change. Animating from one to the other is right for a thing that moves on its own, a look that slides or a light that grows, and is the cheapest means for it; reach for it before anything higher. A mouth or a finger animated this way is an action a body performs.

### `scroll`

- The trial image was 12000 × 1200, painted in segments of 2400. Each segment inherits the height and the tangent of the one before at the ridge line, the field edges, the middle of the road and the road's width. Paper grain went over the whole once, at the end.
- The layers share one size and one origin: sky light, far hills, fields and road, near trees and poles, glare. The window and the passenger are placed at framing.
- Near things pass fastest. The sense of distance comes from the difference in speed, not from the speed.
- Look at every seam twice, once with the near layer on and once with it off. Of four seams, one still showed where a field's edge turned.
- Compose vertical video separately. A horizontal image cropped to vertical may keep little over 10% of its width.

### `layers`

- **Most of what this means was built for is an action a body performs**: an arm that reaches, a coat that slips off a shoulder. Those follow "What may move inside the picture". A whole animal or a whole object that drops, crosses or swings is a thing that moves on its own, and needs only the first three notes below.
- **Six kinds of asset, numbered.** `BG` empty scenery, `CH` people, `PR` props, `DT` hands and actions, `FX` masks, light and reflection, `TX` writing. Two letters and two digits; the file name carries the asset, the view or state, and a version.
- **Empty scenery is painted whole, with nobody in it.** When a figure moves aside, what was behind must be there.
- **Record anchors when a figure is cut out.** Soles for where it stands, shoulder ends for a coat, the hollow of the neck for a necklace, the wrist for a hand. Record the original canvas size and the crop offset with them.
- **A garment over a body is two pieces**: back piece, then the body, then the front piece. **A mirror is three**: the reflected wall and figure inside a mask, and the frame on top. A back view is never flipped to make the front, and one progress value drives the person and the reflection together.
- **One drawing brief per layer**: what to draw, what to save separately, what to leave out. Leave out other layers' people and shadows, any writing, and a fake transparency grid.
- **Paper grain and the final grade go on at the end of compositing.** Grain painted into each layer moves with the figure.
- **Stack from back to front, writing last.**
- **Step through three places frame by frame.** Occlusion: until the frame you chose, the audience cannot yet see what is hidden. Contact: the fingertip arrives at the named frame and point, and afterwards neither slides nor passes through. Reflection: nothing reflected leaks outside the frame.
- **Limits met so far**, with parts cut out and moved by a program. A hand moves as one piece, with no finger joints. Eight people drawn on one sheet cannot be seated again one by one. Walking was shown only as a half figure rising and leaning.
- **Cost.** Five shots took nine asset groups, 21 layer images and 11 source paintings.

### `frames`

Never made. The proposal on record: keep the layered scene and the camera, and draw only the performance. Five seconds at 25 frames a second is 125 frames, carried by about twelve drawings, each held. Fix the background and the key poses first, then add the in-between poses. The risk is Fact 5: drawings generated one at a time change the features and make the texture flicker. Run a fit test before promising any of it.

### `video`

What the tool can do is in `tools.md` in the personal settings. What belongs here is when to decide: mark the pairs at the storyboard, two stills from one camera position with one thing changed, and draw them as a pair. Make and lock the film as stills first, so that the film is whole whether or not the generated move works. Not tried: whether a tool honours the last frame, and whether it keeps the painting style of an illustration it starts from. This is a move between two stills, and not a method for making a film from generated video, which this skill does not have. The little that is known about the camera in such a film is in the next section.

## The camera in generated video

This skill has no method for a film made of generated video. What is here concerns the camera only, and rests on one trial: two ten-second clips from one tool, each started from a first frame (observed). Treat every line as untested beyond that.

- **The first frame sets the shot size.** A clip starts at the size its first frame was drawn at, so the film's line of shot sizes is its row of first frames. Lay the first frames out as a row and do the checks under "Shot design" before any clip is generated; a first frame at the wrong size is drawn again, and a clip cannot fix it.
- **The tool moves the camera on its own.** The words written for both clips asked for a fixed camera with no push or pull, and one clip drifted to the right. So write for every clip either one move, with where it starts and where it stops, or that the camera holds; and check the clip against it by finding one thing that should not move, a tree or the horizon, in the first frame and in the last.
- **A change of size inside a clip is a move.** Going from a hand to the whole figure is a pull out, and needs its reason like any other.
- **Not known**: whether the tool follows the words for a move, which words it follows, and whether a move can be held to a given second.

## Writing in the picture

Writing the audience has to read, such as letters on a door, a sign or a letter, is by default its own `TX` layer, typeset and placed, not painted by the image model (convention). A wrong character is then a text edit and not a new image, and the writing can arrive with the action: in one trial the ink showed only as far as the pen had travelled, the pen's path being a curve the program followed. Match the surface it sits on, in perspective, colour and wear, or it looks stuck on. Whether and how such writing is kept is decided by the user at the sample scene.

## Choose by what changes in the shot

The last column applies at a place the user named, or one the maker proposed and the user kept.

| What the audience has to see | By default | Where an action is animated |
| --- | --- | --- |
| Nothing changes: two people standing and talking | `static` | |
| We are travelling and the place goes by: a window, a corridor, a landscape | `scroll` | |
| Attention closes in on one thing already in the picture | `frame` | |
| The air of the place: wind in grass, rain, steam, a lamp | `effect`, or one `overlay` layer; sound too, if the film has it | |
| Where someone looks | `overlay`: the eyes slide and everything else holds | |
| A whole animal or thing moves: it drops, crosses, swings open | `layers`, with the thing as one piece | |
| One thing has changed: gone, open, put out | Two stills from one camera, cut | |
| A face changes: it darkens, tightens, speaks | A new still of the reaction | `overlay` or `frames` |
| A hand does something to a thing: touches, writes, pushes, hands over | A still at the moment of contact, or two stills, before and after | `layers`, with the arm drawn apart |
| Which person in a group to look at | A closer still, or `frame` towards that person | `layers`, with someone crossing in front |
| Time passes | Cut to a still drawn again; `effect` for a slow change in the place itself, such as colour fading or light moving across | |
| Writing appears | `TX` layer, arriving on a cut | `TX` layer, timed to the hand that writes |

## Choose by the size of the film

The unit of cost is the extra image; "Seven means, cheapest first" gives it for each. For `video` the number of tries is unknown.

How much a film moves is taste and cost together, so the user decides it in the adaptation plan (the Premise). Three things are asked, apart from any they have already answered:

- **How much the framing moves.** No number is fixed. One ten-minute film used `frame` on about one shot in five and `scroll` once; the user has not said whether that was too many or too few.
- **How much moves on its own inside the picture.** No number is fixed here either. Say which kinds this film would use, wind, water, light, an animal, eyes, and roughly how many shots.
- **Whether any action a body performs is animated.** By default none (setting: Action animation). If they want to try, or the maker proposes it, name the places and say what each costs in extra images; each is still settled by the clip beside the stills.

A space that returns is what makes `layers` affordable: one empty corridor and one door, drawn once, serve every shot set there. `need` counts the shots for each place.

## The motion pass over the whole film

Shot by shot, the choices above are the maker's. What a director adds is the view of the whole film. Do that pass once the rough board is laid out and before any asset is prepared.

1. For each shot, answer what changes inside it, and put the three questions to it. A camera move is written `frame` or `scroll`; a thing that moves on its own gets the lowest means that shows it; an action a body performs gets a second still in the shot list and a cut, unless it is a place the user named or the maker proposes to animate.
2. Read the Motion column from the top as one line. The quietest place is still. By default no three shots in a row move the same way. A still shot after a moving one has weight; several moving shots in a row have none. By default any animated action is at one of the major scenes the plan names.
3. Count the shots under each means and the extra images, and put it on one page, `work/board/motion.md`, with the list of moving shots and one line each on what changes. List apart every shot that moves inside the picture, each with what it is that moves and which of the two kinds it is. An animated action that is neither named by the user nor marked as a proposal is a fault. `check` lists the shots and gives the count; it cannot tell the two kinds apart.
4. Hand the page over with the rough board. Within what the plan set, it needs no separate approval. If the film now wants more than the plan allowed, ask.

## Where each decision is made

Each is made at the earliest step where it can be (Fact 8). An image drawn whole cannot be taken apart afterwards; it is drawn again.

| Step | What is decided |
| --- | --- |
| 1, adaptation plan | How much the framing moves, how much moves on its own inside the picture, and whether any action a body performs is animated, by default none. The user decides |
| 3, rough board | The means for each shot, and the motion pass. Layers are assets, so they come out of the shot list like every other asset |
| 4, design and sample scene | The film's fastest camera move is in the sample scene. One shot of each kind of thing that moves on its own is in the sample too. For each place where an action is animated: the clip and the same shot in stills, side by side, for the user to choose, the maker's proposals included; one drawing brief per layer; a fit test for every means this film has not used before. The frame rate is fixed here, by default 24: the trials ran at 25 frames a second, and one film stuttered at 24 and was cured at 60 |
| 6, compositing | A staging file for the film and a renderer that can be run again |

The staging file holds, for each shot, its time, the order of its layers, positions and scale as curves over time, focus and light. Beside it, a layer desk helps: a page that plays the staging in a browser and lets you switch layers off, drag them and step by frame, so that the user can try a move. Judge speed and final quality from the rendered video. Neither tool is part of this skill yet; those made for earlier films are among the cases in `H/_shared/cases/`.

## Checks

- **Every shot that moves inside the picture**: put the three questions to what moves. If one answer is yes, has the user watched the clip beside the same shot in stills, and kept it, or left the choice to the maker? If not, it is a still.
- **Sound off, no subtitles**: can you say what changed in each moving shot?
- **Every camera move**: does it stop on what its kind promised? A push ends on the thing that matters, a pull out on the situation, a pan on the second of two connected things.
- **Every generated clip**: did the camera do what was written for it, and no more?
- **Frame by frame** at every contact and every occlusion.
- **For `overlay`**: compare the fixed areas of the two images pixel by pixel.
- **On a phone at normal speed**: does the fastest move stutter? Measure how far the picture shifts between two neighbouring frames.
- **Someone who has not read the story**: note the moment they first understand the action. Every judgment on the trials so far was made by people who knew the plot.
