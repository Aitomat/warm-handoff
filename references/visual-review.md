# Visual Review: Pictures and Film

The agent tests and delivers marked pictures plus one film. The human watches, pauses and says only what they notice.

<!-- rule:VR-01 -->
## Test yourself before asking

Run every test you can run yourself, and look at every result picture before showing it. Leave to the human only what needs their hardware, their account or their experience (group A in HF-11). A defect you find goes to repair, or into the film clearly named as open; never leave it for the human to discover.

<!-- rule:VR-02 -->
## Picture or film

- **Picture:** one state that can be judged at a glance. One to three tests need no film.
- **Film from pictures:** from about four tests, so that one viewing replaces a list of steps.
- **Screen recording:** movement, timing, focus, sound or an order of steps. A still picture proves none of these, and neither does a film made of stills.

<!-- rule:VR-03 -->
## One picture per test

- Every test has a number, one picture and one short sentence saying what to look for. Number and wording match the test list of the handoff.
- Frame and arrow point at exactly the spot in question, at most two spots per picture.
- All pictures lie in **one** folder, with telling file names in viewing order: `03-export-button-complete.png`, not `shot7.png`. Film and time list lie there too or right beside it.
- Capture the state that was tested, from a test instance with invented data where possible.

<!-- rule:VR-04 -->
## Check privacy before showing

Look at every original at full size: names, addresses, messages, customer data, keys, paths, other windows, notifications. Take the picture again without them. `crop` removes the surroundings, but the original stays in the folder. Marking hides nothing. Nothing is uploaded or published without explicit permission.

<!-- rule:VR-05 -->
## Create pictures and film

`scripts/review-video.sh LIST.json FILM.mp4` writes the marked pictures, the film and `FILM.json` with start and end of every test in seconds. `scripts/mark-image.swift LIST.json` writes only the pictures; `--help` lists all fields.

```json
{
  "language": "en",
  "source": "originals",
  "output": "marked",
  "title": "Review of two tests",
  "subtitle": "Pause and say what you notice",
  "color": "#FF1493",
  "images": [
    {"number": 1, "file": "save.png", "text": "the Save button is complete",
     "boxes": [[425, 205, 180, 54]], "output": "01-save-button-complete.png"}
  ]
}
```

- `boxes` are `[x, y, width, height]` in pixels of the original, origin top left. Paths are relative to the list.
- `prefix` replaces "Look here:", `font`, `textColor` and `background` change the look.
- Large windows with a small target get a magnifier in the picture and a move towards the target in the film; `zoom` overrides this per picture.
- Afterwards view every marked picture and at least one frame per test in the film: does the frame sit on the right spot, is the text readable?

**Platform:** verified on macOS with the Xcode command line tools and an `ffmpeg` that has `libx264`. Both scripts need macOS because they draw with AppKit; on Linux there is no marking, no zoom and no time list. There, mark the pictures with another tool and join them, five seconds each (command tried on macOS only):

```sh
ffmpeg -framerate 1/5 -pattern_type glob -i 'marked/*.png' -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p" -r 30 review.mp4
```

<!-- rule:VR-06 -->
## Only deviations need an answer

Put film, picture folder and length at the top of the test list, with one shared answer field "deviations only". A number, a time in the film or a sentence is enough; `FILM.json` translates a time into its test. Silence is not acceptance: without an answer, the test counts as shown, not as confirmed.

<!-- rule:VR-07 -->
## Say what was really checked

Name the evidence for every test: **operated** in the running program, **rendered** from a view or test, or **drawn** as an illustration. Rendered is not operated, and a film proves only that these pictures exist. Never call anything tested that was only rendered; what was not checked is listed as open.

See [handoff format](handoff-format.md) (HF-11, HF-12) and [evidence scope](evidence-scope.md).
