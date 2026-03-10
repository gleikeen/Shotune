# Contributing to Shotune

Thanks for considering a contribution.

Shotune is currently in the planning stage. At this point, the most useful contributions are focused, well-scoped, and easy to review.

## Good First Contribution Areas

- Android camera infrastructure and CameraX compatibility notes
- Pose guidance logic and template design
- Cloud scoring API contract and client-side resilience
- Session storage, cleanup policy, and lightweight history UX
- Documentation, architecture notes, and milestone breakdown

## Before You Start

- Open an issue first for large changes, new modules, or dependency changes.
- Keep proposals concrete: problem, approach, tradeoffs, and scope.
- If the change affects camera behavior, include tested device models and Android versions when possible.

## Pull Request Guidelines

- Keep each PR focused on a single topic.
- Update related docs when behavior, architecture, or scope changes.
- Avoid adding closed-source SDKs or vendor-specific workarounds without discussion.
- Prefer safe fallbacks over device-specific hard failures.
- Include screenshots, logs, or short screen recordings for UI or camera-flow changes when available.

## Commit and Review Expectations

- Use clear commit messages.
- Call out risks, assumptions, and untested paths in the PR description.
- If tests exist for the touched area, run them and report the result.
- If tests do not exist yet, explain how the change was verified manually.

## Code Style

- Prefer simple, readable Kotlin and data-driven configuration.
- Keep UI state in `UiState`-style models rather than wiring camera objects directly into UI code.
- Do not block the main thread for camera, image analysis, or network work.

## License

This project is licensed under the MIT License. See [LICENSE](/Users/yangjipeng/github/Shotune/LICENSE).

By submitting a contribution, you agree that your contribution will be licensed under the same MIT License.
