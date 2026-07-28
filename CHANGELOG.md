# Changelog

## [1.1.0] - 2026-07-28

### Added
- Native Gemini tool calling support — `FunctionCall` parts (incl. `thought_signature`) preserved between turns
- `ToolCall.native` field for provider-specific SDK objects
- Recursive tool execution loop in `ChatUseCase` (max depth 5)
- Integration tests for OpenAI, Anthropic, and Gemini providers

### Changed
- Tool execution moved from `interface` layer into `ChatUseCase._continue()`
- `ToolRegistry.to_llm_schema()` now generates OpenAI-compatible function schemas
- `Message.to_dict()` filters `_`-prefixed metadata (non-serializable native objects)
- `GeminiProvider` caches native `Content` in message metadata; prefers cached on re-entry
- `app.py` simplified — removed `_process_tool_calls`, passes `tools` dict to `ChatUseCase`

### Removed
- `ToolExecutionUseCase` (merged into `ChatUseCase`)
- `display_tool_call()` formatter (tool calls shown via `display_message`)

### Fixed
- `400 INVALID_ARGUMENT` when Gemini function calls carry `thought_signature`

## [0.1.0] - 2026-07-28

### Added
- Project scaffolding with Clean Architecture
- Configuration via `.env` file
- CLI entry point with `ai-cli` command
- Multi-provider support: OpenAI, Anthropic, Gemini
- Tool system: read files, edit files, run bash commands
- Chat history persistence
- Rich terminal UI
- Docker support
- CI pipeline with GitHub Actions
- MIT License
