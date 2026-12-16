# Web dashboard kit

For a working reference, open the [synthetic dashboard](../examples/admin-expenses-reflex/README.md). The [Copilot instruction](../.github/copilot-instructions.md) maps each design decision to a local skill. It also works without the example in a different framework.

## Use in a work repository

After approval, open this harness in VS Code, run `/install-harness` and provide the target repository and this **Skills** value:

```text
frontend-design,impeccable,better-layout,better-typography,better-ui,design-motion-principles,ui-ux-pro-max
```

The installer copies skill folders, **not** repository instructions. Copy the **Web dashboards** section from [copilot-instructions.md](../.github/copilot-instructions.md) into the target's `.github/copilot-instructions.md` once. Preserve existing instructions. The example, its Python dependency and browser tests are not required by the skills.

Open the target in Copilot Chat and try:

> Design a responsive spending report using the local dashboard skills. Show the trend against budget, explain the largest exception and let me inspect the underlying rows. Use synthetic data. Show the reading order first and tell me which checks you actually ran.

Check that the proposed report answers a specific question, that the charts and table agree and that navigation works with one click and the keyboard. Do not accept a visual resemblance alone.

## Source and client review

These are offline **text-only** packages. None bundles executable scripts, makes network calls, writes generated files or requires MCP, hooks or plugins. Code snippets are reference material. No client approval is recorded; inclusion is not permission to install or run commands.

| Local skill | Upstream revision | License and scope |
| --- | --- | --- |
| [frontend-design](frontend-design/SKILL.md) | [Anthropic](https://github.com/anthropics/skills/tree/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f/skills/frontend-design) | Apache-2.0; original entry point and license |
| [better-layout](better-layout/SKILL.md), [better-typography](better-typography/SKILL.md), [better-ui](better-ui/SKILL.md) | [Jakub Krehel](https://github.com/jakubkrehel/skills/tree/6d2a28b2c2fe56c853c4c5be6eebaac669a1e663/skills) | MIT; original Markdown guides and local references, no agent configuration |
| [impeccable](impeccable/SKILL.md) | [Paul Bakaus](https://github.com/pbakaus/impeccable/tree/9196bd73e0dd7c6b949ace432922ed1fbc1236e8) | Apache-2.0; dashboard adaptation with Operate reference, no engine or downloads |
| [ui-ux-pro-max](ui-ux-pro-max/SKILL.md) | [Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/a3cceff753ff78e86908584bf1c36e4fbfb4365b) | MIT; dashboard adaptation with static checklist, no search or preview scripts |
| [design-motion-principles](design-motion-principles/SKILL.md) | [Kyle Zantos](https://github.com/kylezantos/design-motion-principles/tree/4a9ca879f24a361f4dca4174fe2da0f67b5ddee3) | MIT; dashboard adaptation of creation and audit principles, no report generator |
