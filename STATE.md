# Beachview: where it stands (26 December 2026)

## Done
- Step 1, all ten rough pictures mended: judged, see below.
- Step 2, full quality: five whole circles (360 degrees), 8192x2730 each. The layers for the page come out of them.
- Step 3, the page: `beachview.html`, a full draft. **Not judged yet.** `sources/page/EMBED.md` tells how to lay it behind another page.

## What the owner said, word for word
- To step 1: "Yes, lets advance to full quality here, and yes this is good."
- "Will it allow for full 360 degree rotation of the scene in each view?"
- "oh, that will need to be changed then. The requirement is a full 360 rotation for each view to be embeddable as a background in a webpage."
- With the file `boardroom-round.html`: "here is an example scene"

## Chosen without asking
- One circle serves computer and phone; a phone makes itself a smaller copy (4096 pixels) of the one picture, so nothing lies in the page twice.
- On the land side, seen only when one turns round: more palms, dune grass, and a full moon that rises opposite the sunset. It is painted into the sky and gives no light.
- Each page starts a few degrees farther to the left than the approved pictures, so that the words stand clear of sun, pier and posts.
- The example's words are taken as they are. All five steps are planned, so all five posts are bare stakes; two projects, so two lamps burn. To see the other states: `beachview.html?steps=done.done.working.planned.planned&projects=5#roadmap`.
- Seen from the other places the far posts and the pier's lamps are always lit as in the first drafts; only the page's own place follows the words.
- Headings use the visitor's own system letters: no font lies in the page.
- Both cores were used, none kept free: the box has only two and nothing else ran on it.
- "Less motion" and no WebGL: a still picture. Such visitors cannot turn it unless they press "Let it move".

## Checked, in a browser without a graphics card (Chromium)
- Dragging, arrow keys, buttons and the way back; the glide from page to page; the menu; the scene behind another page (`?bare`).
- No request to any other address. The page weighs 4.22 MB. No scrolling at 1280x720 and 1440x900.
- Light: 20 pictures a second over 4 seconds, in 144 fields: no field changed by more than 0.0061 (of 1) from one picture to the next, nor by more than 0.11 in all.
- Contrast of all words in the starting view, against the brightest places behind them: 5.2 or more.
- Less motion, no WebGL, no JavaScript: the still pictures show.

## Not checked, or weak
- **No real graphics card and no real phone.** Smoothness is not known. The scene makes itself coarser when it runs slowly.
- Not tried in Firefox or Safari.
- When a visitor turns the view, brighter places can come to lie behind the words; contrast was measured in the starting view only.
- The moving water still bends the lower end of a few far pier legs a little.
- The moon and the land side were chosen by us and have not been judged.

## Licences
Pictures, models, scripts and page are our own work; nothing from outside is in them. Tools: Blender as a Python module (GPL; it does not bind the pictures), numpy (BSD), Pillow (MIT-CMU), ffmpeg, Playwright for the test pictures (Apache 2.0).
