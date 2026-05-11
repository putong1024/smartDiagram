# CLAUDE.md

This repository is the shared workspace for smartDiagram.

## Project Shape

- `smartDiagram-server`: Spring Boot 3.2 / Java 17, business API, auth, orchestration, render scheduling
- `smartDiagram-admin`: Vue 3 + Vite + Element Plus admin console (Pinia, Vue Router, Axios)
- `smartDiagram-app`: WeChat Mini Program user client
- `smartDiagram-web`: Vue 3 + Vite + Element Plus browser client, same stack as admin, port 3001
- `smartDiagram-draw`: Python rendering engine (cairosvg optional)

## Current Ground Rules

- Keep `IR JSON` as the only contract between `server` and `draw`
- Do not merge admin, app, and web into one codebase
- Keep backend responses in `Result<T>` and `Result<PageResult<T>>`
- Prefer constructor injection in Java and `<script setup lang="ts">` in Vue
- Do not revert user changes or unrelated edits
- Prefer `src/store/` (singular) over `src/stores/` in admin/web

## Current Status Snapshot

- `smartDiagram-web`: Full implementation — login (wx + mock_dev fallback), workspace, template list, chart generation (ER/flow/class), my charts (list/preview/export/delete). All pages connected to real backend APIs. Build passes.
- `smartDiagram-admin`: All views wired to real endpoints. `store/` is the canonical path, `stores/` kept as backward-compat re-exports. Build passes.
- `smartDiagram-server`: Full CRUD for templates/users/charts/assets, admin auth, wx login (real code2session + mock fallback), settings persistence via `system_config` table, OSS service interface with local data URL fallback. Chart generation produces SVG + PNG + VSDX in single call. Export endpoints return correct format without fallback. Unit tests for `ChartGenerationService` and `TemplateController`.
- `smartDiagram-draw`: All parsers implemented (SQL, flow text, Java), renderers produce SVG/PNG/VSDX via `--format` CLI arg. `layout.py` replaced with topological sort + grid layouts, `vsdx_exporter.py` implements minimal VSDX XML packaging. Python tests for all parsers + `_build_structured_ir`.

## Working Order

1. Update docs when architecture changes
2. Add missing features incrementally
3. Continue server/draw placeholder replacement
4. Keep changes incremental and easy to review

## Frontend Rules

- `admin` and `web` both use Vue 3 + Vite + Element Plus + Pinia + Vue Router + Axios
- Keep request, router, and store layers explicit
- Keep auth and API contracts aligned across admin/web/app
- Prefer shared backend contracts over duplicated business logic
- `admin` for operations, `web` for browser users, `app` for WeChat users — never merge routes
- Web uses workspace-oriented layout (header nav, no sidebar), admin uses sidebar layout

## Backend Rules

- Use constructor injection only
- Controllers return `Result<T>` only
- Page queries return `Result<PageResult<T>>`
- All render and file IO should stay out of controllers
- Render calls must keep timeout and error handling
- OSS access goes through `OssService` interface (swap impl via `isAvailable()`)

## Python Rules

- Keep renderer responsibilities single-purpose
- CLI entry should stay thin
- Add type hints for public functions
- Do not mix layout, export, and parsing concerns
- `layout.py` provides layout functions (no external deps needed), `vsdx_exporter.py` builds VSDX ZIP packages

## When Continuing Work

- Read `README.md`, `doc/项目架构与开发规范.md`, and `doc/迭代基线与交付清单.md` first
- Treat `smartDiagram-web` as a first-class module, not an optional addon
- Keep docs synced with any contract or structure change
