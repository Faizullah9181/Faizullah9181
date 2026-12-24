# How to change things

The charts redraw themselves every day (`.github/workflows/profile-charts.yml`). The files to edit are in `studio/charts/data/`. Run `git pull` before each edit, since the daily job commits too. Push the edit and the page follows. If something is wrong, the run stops, says what to fix, and leaves the page as it was.

| To | Do this |
|---|---|
| Add a product | Give the repository the topic `showcase` on GitHub. Its name, description, main language and website are read from there. |
| Take that product off | Remove the topic. |
| Change how a product appears | Add a line to `projects.json`: `{"repo": "my-repo", "name": "My Repo", "line": "One short line", "order": 3, "drawing": "web"}`. Everything but `repo` is optional. `"about"` is a longer line for the optional table. `"live": false` hides the live link. |
| Add a tool | One line in `stack.json`, in its group. The first tool of a group is set large, and the order is the order on the board. |
| Add or end a job | `roles.json`. The current job has `"to": null`. A new job also needs an entry in `estimates.json`. |
| Change the split of a job | `estimates.json`. Each job adds up to 100. |

`github.json` and `commits.json` are written by the refresh, so leave them alone.

Drawings: `gigan`, `f433`, `kachua`, `esketcher`, `codestash`, `cloudcost` belong to one product each. `agent`, `model`, `data`, `terminal`, `api`, `infra`, `web`, `parts` are for everything else and are picked from the topics, then the main language.

- Products marked `"always": true` need no topic. Their `id` keeps them on the page after a rename.
- The page holds twelve products. With more, it shows the twelve pushed to most recently.
- Order is a position: the listed products are 1, 2, 3 and so on, so `1.5` goes between the first two.
- If a job changes, change the picture's `alt` text in `README.md` too. The refresh does not touch the text of `README.md`. To get a table of products with links, put the lines `<!-- projects:start -->` and `<!-- projects:end -->` where it should go.

Try an edit at home, no network needed: `python studio/charts/refresh.py --offline`. After changing the code itself, run `python studio/charts/test_refresh.py`. Fetching from home needs `PROFILE_LOGIN` set to the account name. If most products, or many contributions, really are gone, run once with `--accept-lower`.

The commit stadium needs no editing. It counts every contribution since the account began, private ones included while the profile shows them. Each year is a tier, so a new one appears every January. After ten years the oldest tier makes room, but the total keeps counting everything.

The daily commit is pushed with a personal token, saved in the repository settings as the Actions secret `PROFILE_TOKEN` (fine-grained, this repository only, Contents: read and write). If the daily run fails at the checkout step, the token is missing or has expired: make a new one and save it under the same name.
