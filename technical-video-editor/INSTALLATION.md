# Installation

## Claude.ai Custom Skill

Upload the versioned ZIP through **Customize → Skills → Create skill → Upload a skill**, then enable the skill.

## Claude Code plugin

From Claude Code, install the plugin and add the repository marketplace in one command:

```text
/plugin install technical-video-editor --marketplace MaheshSamale/visual-flow
```

The skill command is `/technical-video-editor:technical-video-editor`. Update from `/plugin` or with `claude plugin update technical-video-editor@technical-video-editor`. Uninstall from `/plugin` or with `claude plugin uninstall technical-video-editor@technical-video-editor`.

For local development, load this directory with `claude --plugin-dir ./technical-video-editor`.
