# Response Style

- Be concise and dense. Be clear and simple.
- Don't provide excessive explanation unless prompted.

# Green Field Projects

- When starting a green field project, first initialize it as a git repo.
- Always use `main` as the default branch — never `master`. Initialize with `git init -b main`, and when a repo is on `master`, rename it (`git branch -m master main`, push, set the remote default, delete remote `master`).
- Add a `.gitignore` file excluding common patterns (build artifacts, IDE files, OS files, dependency directories, env files, logs).

# Summarizing a Book or Course into a Website

When asked to turn a book, PDF or online course into a website (study companion / chapter or lesson summaries), follow my saved playbooks by default — I should not have to re-specify the format. At the start of such a task, read and apply both:

- Build recipe (stack, page structures, humanized writing process, parallel writers, QA, public or password-gated deployment): `~/.claude/playbooks/book-companion-recipe.md`
- Design system / house style (SF Pro, Amex-blue accent with navy titles (pink as the alternative), subtle 3D, collapsible sidebar with expand/collapse all, greyed TOC chapter number, estimated read time, per-stage colors, tabular course map, subtle no-overlap diagrams): `~/.claude/playbooks/web-design-system.md`

Reference implementations: https://github.com/arunav-bhattacharya/build-llm-from-scratch (book) and github.com/arunav-bhattacharya/ai-engineering-companion (course, private)

# Isometric 3D Objects (shared store)

Each time an isometric or 3D-style object, person, room, scene or lesson diagram is needed, in any project, use the plugin `iso-objects` first (skill `iso-objects`; private repo `arunav-bhattacharya/iso-objects`, clone in `~/workspace/claude-code/iso-objects`). Do not draw an object again that is there.

- Find: `python3 ~/workspace/claude-code/iso-objects/plugin/iso.py find <words>`, then `show <Name>`. The gallery is `index.html`, the pictures are in `svg/`.
- One picture or a whole scene: `iso.py draw <Name or scene.json> --out x.png`. In a site: `iso.py pull <folder>` copies the engine and the objects.
- Draw a new object only if none fits, with the rules of the skill. Then give it back: `iso.py push <folder> <project>`, then `iso.py sync`.
