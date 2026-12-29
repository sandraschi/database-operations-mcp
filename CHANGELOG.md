
## [Unreleased] - 2026-12-22

### Fixed
- Log entries written in the same clock tick shared an id, and the Logs page skipped them while polling. Ids are now unique and increasing.
- `execute_database_query` and `export_database_query_results` could change data although they were flagged read-only (for example `DELETE FROM t WHERE 1=1 /* no limit */`). Both now refuse writes and more than one statement on every database type; use `execute_database_write` to change data. `quick_table_data_sample` refuses SQL in the table name.
- `export_database_query_results` writes `output_path`, so it is now flagged destructive instead of read-only.
- A query the database rejected was reported as `success: true` with no rows. It now returns `success: false` and the error.
- Regression tests in `tests/unit/test_read_only_tools.py`.

## [Unreleased] — 2026-10-09 (assfix)

### Fixed
- MCPB manifest `${PWD}` -> `${__dirname}` (root + mcpb manifests); bundle now starts on real installs.
- `just bootstrap`: bun-first frontend install (`bun install --frozen-lockfile`, npm fallback) for `bun.lock` tree.
- REST gaps closed (all live-probed 200): `POST /api/chat` + `/api/chat/stream` (SSE),
  `POST /api/llm/chat` + `/api/llm/chat/stream` backend proxy, `GET /api/skills`,
  `GET /api/llm/discover`, `GET /api/llm/models`, `GET /api/llm/onboarding`.
- Added MCP `shutdown_server` self-termination tool (DESTRUCTIVE, 500 ms orderly exit).
- Server-runtime `print()` -> `logger.warning/info` (init/query/schema/help tools, 17 sites).
- `scripts/mcpb-pack.ps1` fleet shim installed; vendored `mcpb/pack.ps1` removed;
  `just pack` now targets the shim (canonical pipeline).
- Dialogic returns: all 18 `db_atomic` tools now guarantee a `message` key via `_with_message`.
- README: Claude Desktop one-liner (`releases/latest/download/install.ps1`) + uvx snippet reference.
- Deleted 11 stale `.bak` files.
- Triaged dependabot PRs #1,2,3,4,6 (commented + closed as superseded: no pinned actions in tree).

### Deferred
- H6 runt domain skill -> `SUGGESTED: skillbuild database-operations-mcp` (needs repo-wide harvest).
- M3 Fleet Starts launcher (lives in mcp-central-docs repo, out of scope for this run).
- Coverage `--cov-fail-under` threshold (tests green; follow-up).

## [Unreleased] — 2026-09-11 (assfix)

### Fixed
- CORS default no longer `*`: explicit localhost:10708/10709 + tauri origins with Tailscale/LAN regex.
- Ruff enforcement: added T20 (print ban) with CLI/test per-file-ignores; removed S110/S112 footgun ignores.
- Added `GET /api/v1/diagnostics` (was documented but missing) and `POST /api/shutdown` (agent self-termination).
- Added root `.env.example`, `just serve`/`fmt`/`ci` aliases, docs stack (CONFIGURATION/DEVELOPMENT/TOOLS/TROUBLESHOOTING/ONBOARDING).
- Session-ctx scaffolds: `.cursorrules` Session Context, `.windsurfrules`, `.github/copilot-instructions.md`, `.claude-plugin` + `hooks/`.
- `start.ps1`: port zombie clearing + TCP readiness poll; `start.bat`: %* passthrough.
- Biome format: fixed topbar.tsx + index.css (biome ci green).

### Deferred (documented in reports/assess-2026-09-11.md)
- Pyright 278 errors (possibly-unbound conn/backup_path), chat skill-first rework, font/contrast sweep, Zustand store, @tauri-apps/api install, Inbox/Skills/Help pages, bun migration.

## [Unreleased] — 2026-06-14

### Added
- Tauri 2.0 native wrapper with `bundle.resources` + `std::process::Command`
- PyInstaller frozen backend embedded in NSIS installer
- CUA-NSIS smoke test (`scripts/cua-smoke.py`, `scripts/cua-nsis-config.json`)
- `just cua-nsis-test` recipe
- Tauri CORS: `tauri://localhost` origins for WebView API access
- `GET /api/v1/diagnostics` endpoint for CUA verification

### Known Issues
- **NSIS installer**: Backend exe crashes on fastmcp's OpenTelemetry dependency chain in `--onefile` mode. Build succeeds but uvicorn fails at import time (`ModuleNotFoundError: cachetools → opentelemetry → importlib_metadata`). Workaround: `--onedir` mode or pin fastmcp without telemetry extras. The HTTP and stdio servers work normally outside the Tauri bundle.

## 1.4.2 - Unreleased

### Added
- **Persistence**: DiskStore via `py-key-value-aio[disk]` for connection state, active connection, preferences, and schema cache. Data directory: `%APPDATA%\database-operations-mcp` (Windows), `~/Library/Application Support/` (macOS), `~/.local/share/` (Linux). Optional `ENABLE_PASSWORD_STORAGE=1` for dev-only password persistence.
- **LanceDB**: New `DatabaseType.LANCEDB` and `LanceDBConnector`; supported in `db_connection` and `get_supported_databases`.
- **Webapp (web_sota)**: FastMCP 3.1 gateway; MCP mounted at `/mcp`, REST `GET /api/tools` and `POST /api/tools/call`; Dashboard and Tools UI (ports 10708/10709).
- **FastMCP 3.1 prompts**: MCP prompt `database_expert` (optional `focus`: general, sql, connections, export) returns instruction text for LLM-as-database-expert using this server's tools. Clients use `get_prompt("database_expert", arguments={...})` to inject guidance.
- **FastMCP 3.1 skills**: Bundled skill `database-expert` exposed as MCP resources (`skill://database-expert/SKILL.md`). SkillsDirectoryProvider registered in config; skill content in `src/database_operations_mcp/skills/database-expert/`.

### Changed
- **FastMCP 3.1**: Upgraded to FastMCP 3.1+; universal gateway and in-process MCP used by web backend.
- **Dependencies**: Added `lancedb>=0.2.0`, `py-key-value-aio[disk]>=0.4.0` for persistence.

### Removed
- **Legacy web app**: Removed `web/` (static-only); web interface is now only `web_sota`.

## 1.4.1 - 2026-01-16

### Added
- **FastMCP 2.14.3 Upgrade**:
  - Upgraded from FastMCP 2.13.0+ to 2.14.3+ for state-of-the-art capabilities
  - Added conversational tool returns with natural language summaries and contextual guidance
  - Implemented sampling capabilities for agentic workflows and complex database operations
  - Enhanced error handling with actionable recovery suggestions and structured error codes
  - Added `db_sampling_workflow` tool demonstrating FastMCP 2.14.3 sampling features
- **Improved AI Interaction**:
  - All portmanteau tools now return conversational responses alongside technical data
  - Better error messages with context-aware guidance and next steps
  - Enhanced tool discoverability through improved response structures

### Changed
- **Requirements**: Updated `pyproject.toml` to require `fastmcp>=2.14.3,<2.15.0`
- **Documentation**: Updated all references from FastMCP 2.13 to 2.14.3 across README, status reports, and standards docs
- **Badge**: Updated README badge to show FastMCP 2.14.3 compliance

### Technical
- **Conversational Returns**: All tools now return `message` field with natural language summaries
- **Error Enhancement**: Error responses include `error_code` and `suggestions` for better programmatic handling
- **Sampling Workflow**: New `db_sampling_workflow` tool for complex database orchestration without client round-trips

## 1.6.1 - 2025-12-20

### Added
- **Calibre Full-Text Search (FTS) Implementation**:
  - New `search_calibre_fts_db` operation in `media_library` portmanteau tool
  - Searches Calibre's `full-text-search.db` using LIKE queries on searchable_text column
  - Intelligent context extraction with search term highlighting
  - Automatic book metadata retrieval (title, author) from `metadata.db`
  - Comprehensive error handling for missing databases and search failures
  - Unicode-safe text processing and output formatting

### Fixed
- **Documentation Updates**: Updated README.md and STATUS_REPORT.md with FTS functionality
- **Cleanup**: Removed temporary demo and test scripts after implementation

## 1.6.0 - 2025-12-19

### Fixed
- **Database Analysis Tool Critical Fixes**:
  - Fixed SQL injection vulnerabilities in database analysis services (structure_analyzer, content_analyzer, error_detector)
  - Corrected PRAGMA syntax errors (removed invalid parentheses from PRAGMA statements)
  - Renamed `db_analysis` tool to `db_analyzer` to resolve FastMCP framework conflicts
  - Updated type annotations for better compatibility (Optional[str] instead of str | None)
  - Fixed table name quoting in SQL queries for security and correctness
- **MCP Tool Registration Issues**:
  - Resolved "near ")": syntax error" when calling db_analysis tool
  - Fixed "TypeError: 'FunctionTool' object is not callable" errors
  - Ensured all database analysis operations work correctly through MCP interface
  - Added comprehensive testing scripts for isolation and verification

### Changed
- **Tool Name Standardization**: Renamed `db_analysis` portmanteau tool to `db_analyzer` across all documentation and code
- **Documentation Updates**: Updated README.md, CHANGELOG.md, and STATUS_REPORT.md with current status
- **Code Quality**: Enhanced database query security and syntax correctness

### Added
- **Calibre FTS Database Search**: New `search_calibre_fts_db` operation in media_library tool for searching Calibre's full-text-search.db database
- **FTS Context Highlighting**: Intelligent context extraction and search term highlighting in search results
- **Cross-Database Book Metadata**: Automatic retrieval of book titles and authors from metadata.db for FTS results
- **Security Improvements**: Parameterized queries throughout database analysis services
- **Testing Infrastructure**: Multiple test scripts for verifying database analysis functionality
- **Error Handling**: Better error messages and validation in database operations

## 1.5.0 - 2025-01-27

### Changed
- **Phase 4 & 5 - Comprehensive Portmanteau Documentation**:
  - Enhanced all portmanteau tool docstrings to meet cursor rules standards
  - Added Prerequisites, detailed Parameters (format/examples/validation), Returns structure, Usage scenarios, Errors sections, See Also
  - Enhanced database tools: `db_connection`, `db_operations`, `db_schema`, `db_management`, `db_fts`, `db_analyzer`
  - Enhanced support tools: `help_system`, `media_library`, `windows_system`
  - Enhanced browser tools: `firefox_bookmarks`, `firefox_profiles`, `browser_bookmarks`, `chromium_portmanteau`
  - Enhanced remaining tools: `system_init`, `firefox_backup`, `firefox_curated`, `firefox_tagging`
- **Tool Consolidation Completion**:
  - All individual tools successfully consolidated into portmanteau tools
  - Deprecated modules marked with clear migration paths
  - Reduced tool count from 124+ individual tools to 23 portmanteau tools
- **README.md Updates**:
  - Updated tool overview to reflect portmanteau structure
  - Added deprecated tools section with migration paths
  - Clarified operations available in each portmanteau tool

### Fixed
- Fixed syntax error in `db_operations.py` (ternary expression in list comprehension)
- Fixed all line length linting errors in enhanced docstrings
- Resolved dependency conflict with `py-key-value-aio[disk]` (removed explicit requirement, managed by fastmcp)

### Added
- Comprehensive docstring sections following cursor rules:
  - Prerequisites for each operation type
  - Detailed parameter documentation with format, validation, ranges, examples
  - Complete Returns structure documentation
  - Usage scenarios and best practices
  - Common errors with cause/fix/workaround patterns
  - See Also cross-references

## 1.4.0 - 2025-10-30
- Add unified Chromium portmanteau tool (`chromium_bookmarks`) for list/add/edit/delete
- README: add Chromium portmanteau usage; version badge updated
- Ops: GitLab CE eval docs and Tailscale Serve/Funnel notes (non-code)

## 1.3.0 - 2025-10-30
- Add Chrome/Edge/Brave write tools and cross-browser sync writes
- Descriptive Firefox write failure errors ("error. firefox must be closed")
- README restructured: database first, bookmark tools second; badges on top
- Add MCPB package installation instructions; dual stdio/HTTP docs
- Ruff config updated; all lint checks pass
- Tests updated; all tests pass on Windows

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - 2025-10-25

### Added
- Consolidated Firefox portmanteau tools for better organization
- Comprehensive portmanteau tools with extensive FastMCP 2.12 docstrings
- Standardized CI/CD workflows across all GitHub Actions

### Changed
- **Firefox Tools Consolidation**: Reduced from 6 separate tools to 2 comprehensive portmanteau tools
  - `firefox_bookmarks`: Consolidates all bookmark operations (bookmarks, tagging, curated, backup)
  - `firefox_profiles`: Consolidates all profile operations (profiles, utilities, system)
- **CI/CD Improvements**:
  - Fixed test paths to use `tests/unit/` directory
  - Removed duplicate workflow files (`release-workflow.yml`, `build-and-release.yml`)
  - Standardized on `uv` package manager and Python 3.12
  - Fixed pytest availability issues in beta testing workflow
- **Tool Count**: Reduced from 15 to 11 comprehensive portmanteau tools
- Updated README to reflect new consolidated Firefox tools structure

### Fixed
- Pytest conflicts in beta testing workflow (test files no longer start MCP server)
- Removed redundant GitHub workflow files
- Test path standardization across all workflows
- Security workflow semgrep dependency handling

## [1.2.0] - 2025-10-15

### Added
- Comprehensive tool docstring standards and migration
- MCPB packaging system to replace obsolete DXT
- Firefox Portmanteau Tools & Dual Interface Support
- Complete CI/CD pipeline with modern GitHub Actions
- Enhanced documentation and testing frameworks

### Fixed
- CI/CD workflow failures resolved
- MCP Server Startup Issues & Firefox Database Access
- Import and dependency issues resolved
- Error handling and logging enhancements

### Changed
- Reorganized MCPB files into mcpb/ folder tree
- Updated CI workflows and build processes
- Improved code structure and organization

## [1.1.0] - 2025-01-15

### Added
- Comprehensive tool docstring standards and migration
- MCPB packaging system to replace obsolete DXT
- Firefox Portmanteau Tools & Dual Interface Support
- Complete CI/CD pipeline with modern GitHub Actions
- Enhanced documentation and testing frameworks

### Fixed
- CI/CD workflow failures resolved
- MCP Server Startup Issues & Firefox Database Access
- Import and dependency issues resolved
- Error handling and logging enhancements

### Changed
- Reorganized MCPB files into mcpb/ folder tree
- Updated CI workflows and build processes
- Improved code structure and organization

## [1.1.0] - 2025-01-15

### Added
- Gold Status achievement for Glama.ai integration
- Enhanced MCP server stability and performance

## [Unreleased]

## [1.0.0] - 2025-01-01

### Added
- Initial release with core database operations functionality
- Basic MCP server structure and tool registration
- Windows integration capabilities
- Documentation and setup instructions

---

**Repository**: database-operations-mcp
**Last Updated**: 2025-01-01
