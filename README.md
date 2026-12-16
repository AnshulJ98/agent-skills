# agent-skills

The skills I use with coding agents. Each folder is one skill: a `SKILL.md`
that the agent loads when a task matches its description, plus the scripts and
assets it needs.

| Skill | What it does |
|---|---|
| [d2-diagrams](d2-diagrams/SKILL.md) | D2 syntax reference and styles for backend, service and AWS CDK architecture diagrams |
| [decisions](decisions/SKILL.md) | Analyzes a technical choice with Goal-Options-Plan and records it as an ADR |
| [git-patterns](git-patterns/SKILL.md) | Bisect, worktrees, autosquash fixups, reflog recovery and merge-conflict strategy |
| [html-docs-microsite](html-docs-microsite/SKILL.md) | Builds one self-contained HTML site from Markdown, with navigation, search, D2 diagrams and embedded images |
| [kitty-orchestrate](kitty-orchestrate/SKILL.md) | Parked: drove kitty workspaces and the agent sessions in them; kitty is retired |
| [map](map/SKILL.md) | Prints a digest of a TypeScript, JavaScript or Python module before work starts in it: reading order, fan-in, exported signatures |
| [testing-patterns](testing-patterns/SKILL.md) | Picks how to test code by its kind: functional core and imperative shell, seams, characterization tests |

## d2-diagrams

The skill gives the agent D2 syntax, architecture patterns and shared light and
dark styles. The output is an editable `.d2` source and a PNG diagram with
nested containers and a class vocabulary.

```sh
d2 --layout elk docs/media/example.d2 docs/media/d2-light.png
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/d2-dark.png">
  <img src="docs/media/d2-light.png" alt="Order platform diagram with planned notifications, an external email provider and a class legend" width="1000">
</picture>

## html-docs-microsite

The skill tells the agent how to structure Markdown and use the bundled builder.
The output is one self-contained HTML file with navigation, search, D2 diagrams
and embedded images. The screenshot shows the example's Build pipeline page.

```sh
uv run html-docs-microsite/scripts/build.py html-docs-microsite/example /tmp/agent-skills-media/example.html
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/microsite-dark.png">
  <img src="docs/media/microsite-light.png" alt="Build pipeline page with sidebar navigation, a D2 diagram and build steps" width="1000">
</picture>

[Regenerate the screenshots](docs/media/README.md).

## Install

```sh
git clone https://github.com/AnshulJ98/agent-skills ~/Dev/agent-skills
ln -s ~/Dev/agent-skills ~/.agents/skills
```

To use a single skill, link or copy only its folder into your agent's skills
directory.

## Tests

```sh
./check.sh   # every test file; needs uv, node, the d2 CLI and ast-grep
```

CI runs the same command on every push to `main` and every pull request.

## Notes

- `kitty-orchestrate` is parked: it depends on the kitty and zmx scripts in my archived
  [kitty-workspaces](https://github.com/AnshulJ98/kitty-workspaces) (`config/kitty`), and
  kitty and zmx are retired. It stays as an example, not a drop-in.
- `.gitignore` names `docx`, `pdf`, `pptx`, `xlsx` and `skill-creator`. Those
  are Anthropic's skills ([anthropics/skills](https://github.com/anthropics/skills),
  Apache 2.0). My dotfiles link them into this folder; they are not part of
  this repo.

## License

MIT, see [LICENSE](LICENSE).
