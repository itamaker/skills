# itamaker/skills

[![skills.sh](https://skills.sh/b/itamaker/skills)](https://skills.sh/itamaker/skills)

Agent skills by [Zhaoyang Jia](https://github.com/itamaker): tooling for building, evaluating, and coordinating LLM agents, web page export, PDF study annotation, and Go workspace management. Each skill is a small folder with a `SKILL.md`. They work with Claude Code, Codex and other agents that read skills.

> These skills used to live in separate repositories (`stitch-skill`, `runlens-skill` and so on). They now live here; the old repositories point back to this one.

## Installation

Pick one route. Installing both leaves you with every skill twice.

<details>
<summary><strong>Claude Code</strong></summary>

Register the marketplace once, then install the plugin:

```text
/plugin marketplace add itamaker/skills
/plugin install itamaker-skills@itamaker
```

The plugin is a managed bundle that updates when this repository does.

</details>

<details>
<summary><strong>Codex, and other agents</strong></summary>

```bash
npx skills@latest add itamaker/skills
```

Choose the skills you want and the agents to install them on. To install one skill:

```bash
npx skills@latest add itamaker/skills --skill=<name>
```

</details>

<details>
<summary><strong>For tinkerers</strong></summary>

The same `npx skills` installer writes the skills into your repo as ordinary files you own and can edit. Nothing updates behind your back; pull changes when you want them with `npx skills@latest update`.

</details>

## Requirements

| Skill | Needs |
|---|---|
| runlens, ragcheck, promptdeck, datasetlint | Their CLI: `brew install itamaker/tap/<name>`, or a release binary from the tool's own repository |
| webpage-to-pdf | Google Chrome and Python 3 (the converter ships inside the skill) |
| remote-browser | Node.js 22.18+ with TypeScript support (the skill installs one if yours lacks it), npm, curl and a Cloudflare account; the skill deploys its own Worker for you |
| stitch | Node.js (or Bun) and Stitch credentials: `STITCH_API_KEY`, or OAuth via `STITCH_ACCESS_TOKEN` plus `GOOGLE_CLOUD_PROJECT`. The SDK runner installs itself on first use |
| go-workspace-skill | Python 3, Git and Go, plus a workspace config file (the skill can create one) |
| shipyard | Python 3.11+ for its configuration and native setup helpers; Git and authenticated `gh` for merged-branch cleanup. Native roles are an optional, separate setup step. |
| pdf-study-annotator | Python 3.9+ and PyMuPDF 1.24.3+ for the [local annotation helper](./skills/dev/pdf-study-annotator/references/helper.md) |
| bp | macOS or Linux with bash; nothing to install. Drawing or typing live in an app, and driving web pages, need the session's computer-control or browser tools. |

## Reference

Every skill here is **model-invoked**: the agent reaches for it when the task matches, or you can call it by name.

### Agent Tooling

Command-line tools and skills for building and evaluating LLM agents: reading traces, scoring retrieval, testing prompts and auditing datasets.

- **[runlens](./skills/agent-tooling/runlens/SKILL.md)**: Find failures, flaky tools and latency outliers in agent JSONL traces.
- **[ragcheck](./skills/agent-tooling/ragcheck/SKILL.md)**: Score retrieval runs with P/R/MRR/MAP/nDCG@k and check answers by word overlap.
- **[promptdeck](./skills/agent-tooling/promptdeck/SKILL.md)**: Render prompt templates, expand variant matrices and rank scored variants.
- **[datasetlint](./skills/agent-tooling/datasetlint/SKILL.md)**: Audit JSONL datasets for duplicates, train/eval leakage and label conflicts.

### Web

Work with web pages and web-based design tools.

- **[webpage-to-pdf](./skills/web/webpage-to-pdf/SKILL.md)**: Save a live webpage as a PDF, pixel-exact or with searchable text.
- **[stitch](./skills/web/stitch/SKILL.md)**: Generate and edit Google Stitch designs and turn them into app code.
- **[remote-browser](./skills/web/remote-browser/SKILL.md)**: Cloud browser on your Cloudflare account for JavaScript pages and manual logins.

### Dev

Everyday development workflow.

- **[shipyard](./skills/dev/shipyard/SKILL.md)**: Coordinate Codex and Claude with scoped tests, model routing, CI acceptance, and safe branch cleanup.
- **[pdf-study-annotator](./skills/dev/pdf-study-annotator/SKILL.md)**: Turn PDFs into study copies with concept highlights, bilingual notes, and writing patterns.
- **[bp](./skills/dev/bp/SKILL.md)**: Open apps, sites and files on macOS or Linux from saved nicknames, run tasks across apps, and learn new shortcuts as you work.
- **[go-workspace-skill](./skills/dev/go-workspace-skill/SKILL.md)**: Sync, build and test a multi-repo Go workspace from one config file.

## In progress

Skills still being tried out live in [`skills/in-progress`](./skills/in-progress/README.md). They are not part of the plugin.

## License

[MIT](./LICENSE)
