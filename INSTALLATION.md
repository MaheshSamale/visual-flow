# Installation

## Claude.ai Custom Skill

1. Download the versioned ZIP from the repository's GitHub Releases page (or build it locally with `python3 scripts/build_skill_zip.py`).
2. In Claude.ai, open **Customize → Skills → Create skill → Upload a skill** and select the ZIP.
3. Enable the skill. Start a chat with a face-camera video and its script, and ask for source analysis and a storyboard.

The ZIP has `technical-video-editor/` as its top-level directory. It includes only the standalone Skill package, not repository tooling.

## Claude Code plugin marketplace

From Claude Code, add the repository marketplace and install its plugin:

```text
/plugin marketplace add MaheshSamale/visual-flow
/plugin install technical-video-editor@technical-video-editor
```

Restart or reload plugins if the skill does not appear. The plugin command is `/technical-video-editor:technical-video-editor`.

To update, use `/plugin` and select **Update**, or run `claude plugin update technical-video-editor@technical-video-editor` in a terminal. To uninstall, use `/plugin` or run `claude plugin uninstall technical-video-editor@technical-video-editor`.

For local development, load the plugin directory with `claude --plugin-dir ./technical-video-editor`.

## Compatibility

The Skill uses the shared Agent Skills `name` and `description` frontmatter and ordinary Markdown references. Claude.ai and Claude Code support may differ by client version and enabled tools. The ZIP and marketplace install only distribute instructions and scripts; they do not install FFmpeg, Node.js, or a renderer.
