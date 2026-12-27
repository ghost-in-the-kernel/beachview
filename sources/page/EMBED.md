# Beachview as a background

`beachview.html` holds everything; it asks nothing of any other server.

- **The scene alone:** `<iframe src="beachview.html?bare&view=projects" title="" style="position:fixed;inset:0;width:100%;height:100%;border:0"></iframe>`. `view` is `home`, `about`, `projects`, `roadmap` or `get`.
- **So that visitors can turn it:** the layer with your words over it needs `pointer-events:none`, and each block of words `pointer-events:auto`.
- **To lead it from your page:** `frame.contentWindow.postMessage({ beachview: { view: 'roadmap', turn: 30 } }, '*')`. `turn` is in degrees, to the right.
- **What the pictures show of the founder's words:** the line `id="words"` in the page: `projects` = how many lamps burn on the pier (0 to 7), `steps` = `done`, `working` or `planned` for each post (5). For a trial: `?projects=4&steps=done.done.working.planned.planned`.
