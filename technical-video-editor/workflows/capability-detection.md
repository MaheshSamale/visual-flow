# Runtime capability detection

Before promising a rendered video:

1. Inspect the current client's available file, image, audio, and video tools. Record upload/download support as observed or unknown.
2. Run `scripts/detect_capabilities.py` when Python execution is available. The report checks Python, Node/npm, FFmpeg/ffprobe, common browser executables, locally resolvable Remotion/React project dependencies, and free disk space without installing packages or opening network connections. It reports a render candidate; treat it as readiness evidence, not a render guarantee.
3. Check practical limits: source size and duration, writable storage, execution time, and whether the user can retrieve created files.
4. Confirm Remotion readiness only when Node, project dependencies, a compatible browser, and permission to render are all confirmed. An `npx` command being present alone does not establish readiness. An optional starter is available at `templates/remotion-project/`; it requires a deliberate local dependency install and project-specific adaptation.
5. Select a render plan from observed support. Prefer tools already present. If no renderer is available, prepare the storyboard, project source, or other artifacts supported in-session and state that MP4 rendering is unavailable here.
6. Save the report in the project output directory and state its timestamp and unknowns.

Do not attempt package installation, download binaries, or upload media during capability detection.
