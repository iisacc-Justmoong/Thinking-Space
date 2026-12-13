# Thinking Space

The existing application is a Qt 6 Widgets scaffold. Its normal build still
requires Qt; the previously configured Qt path is not assumed to exist.

On macOS, a separate minimal iiGUI host can be built to review the application
icon without opening a product view. Both build configurations declare the same
icon. See [macOS application icon review](docs/AppIcon.md) for the iiSDKBuilder
configuration, automated checks and development-bundle resource layout. Keep
generated build output under `build/` and source assets under `resources/`.

The [historical Windows build and launch record](docs/WindowsBuildAndRun.md)
describes the scaffold at commit `cea78ef` and its observed limitations.

## Source layout

The existing scaffold lives under `src/`; the icon-review host lives under
`App/`. Build configuration, tests, documentation and resources remain at the
project root.

<!-- workspace-docs:readme:start -->
## Documentation entry points

- Human overview: this English `README.md`.
- Agent instructions: [AGENT.md](AGENT.md).
- Human documentation: [documentation index](docs/README.md).
- Structured agent documentation: [agent index](docs/agent-index.json).
<!-- workspace-docs:readme:end -->

---
수정: Codex (GPT-6) · 2026-12-13 21:31 KST · Windows 빌드 이력 링크 병합

## 작성·변경 기록

- 변경: Codex | 2026-12-13T21:31:43+09:00 | 보존된 Windows 검증 이력의 범위를 명시한다.
