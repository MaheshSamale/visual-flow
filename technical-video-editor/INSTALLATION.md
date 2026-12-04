# Installation

## Claude.ai Custom Skill

Upload the versioned ZIP through **Customize → Skills → Create skill → Upload a skill**, then enable the skill.

## Claude Code plugin

From Claude Code, add the repository marketplace and install the plugin:

```text
/plugin marketplace add MaheshSamale/visual-flow
/plugin install technical-video-editor@technical-video-editor
```

The skill command is `/technical-video-editor:technical-video-editor`. Update from `/plugin` or with `claude plugin update technical-video-editor@technical-video-editor`. Uninstall from `/plugin` or with `claude plugin uninstall technical-video-editor@technical-video-editor`.

For local development, load this directory with `claude --plugin-dir ./technical-video-editor`.
