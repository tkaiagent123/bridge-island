# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.3.0] - 2026-12-03

### Added
- `ai-mapping`: recorded live runs of Mistral-Large-3, gpt-5-mini, DeepSeek-V4-Flash and gpt-5.2 (30 November to 3 December 2026), as cassettes under `experiments/ai_mapping/cassettes/`, so the published results replay offline. Models, versions and call counts are in the cassette README.
- `ai-mapping`: a **sample-agreement flag**. `--temperature` sets the sampling temperature (part of every cassette key) and `--agreement-threshold` the cut-off. With `--trials` of 2 or more the experiment writes `ai_mapping_agreement.csv` (agreement per entry) and `ai_mapping_flags.csv` (escape rate and review load for stated confidence, for agreement and for either, with seeded 95% intervals over cases). Each scored entry now carries a behaviour fingerprint in `ai_mapping_entries.csv`.
- A **Tour** tab for first-time readers: the architecture, the data flow (play all six messages or step through one) and the faults (a red dashed line and a cross show where messages stop, a red dot is a message that cannot be trusted), drawn as inline SVG with CSS animation only (no script; honours reduced motion). Each fault links to a run of it. The Insulin loop tab has the same tour drawn for its own devices.

- The in-browser page counts visits anonymously with GoatCounter (no cookies, nothing you enter), and says so.

### Fixed
- `bridge-island describe` now lists output-only systems such as the sensor.

### Changed
- The Insulin loop tab now has the main simulation's features: a three-step run form with quick starts, your own faults, controller host version, hours and seed, and downloads; scenario files; the full report; guidelines G1 to G8; experiments; and a help page. Clock times in insulin-loop scenario files are checked (00:00 to 23:59).

## [0.2.0] - 2026-11-15

### Added
- The insulin-loop example (Generic Glycemic Loop), synthetic and illustrative, not medical software. It has:
  - an invented controller host, sensors, pumps and a phone display;
  - an invented Bergman-structure patient model with a 30-patient virtual cohort;
  - a declarative interface contract checked at run time by a new, optional contract-monitor partition of the Bridge;
  - ten scenario files, and three architectures (`direct`, `bridge-basic`, `bridge-contract`);
  - guidelines G7 (clinical fail-safe first) and G8 (degradation is visible), for this example only.
- Two experiments: `closed-loop` (10 scenarios x 3 architectures x 30 virtual patients) and `change-ledger` (10 declared changes, with a stated counting model and a sensitivity table).
- `bridge-island envelope check|verify`: a change envelope, and a conformance suite generated from the contract.
- `demo insulin-loop --story`; `report insulin-loop --scenario NAME`; an Insulin loop tab in the app, with a run view, a contract card and a change ledger.
- A requirements traceability matrix (`docs/insulin-loop-traceability.md`), tested so that every cited test exists and passes.
- Units for glucose (mg/dL, mmol/L) and insulin (U, U/h, mU/min); a `quantize` transform; an optional `to_encoding` on `scale_offset`; a `devices:` key in mapping specs.
- Options for slow systems: a bus frame rate on the platform and command/response ports, and a health-scan period on the Bridge. Every default is unchanged.
- A fifth experiment, `bridge-island experiment ai-mapping`: can a model propose the Bridge's mapping for a new baseline version, do the contract checks catch the bad proposals, and how often does a wrong one get through every check marked as confident? Controls (`oracle`, `carry_forward`, a non-AI `heuristic`), three variants (`plain`, `obfuscated`, `perturbed`), replay by default, cassettes for live runs, and an optional `ai` extra for the provider packages.

### Documentation
- Related work now covers the U.S. Air Force OMS Isolator, the A-GRA Vehicle Interface and AMS GRA, with a vocabulary table and where they differ from the Bridge.
- Related work now cites the September 2026 Department-wide MOSA policy.

## [0.1.2] - 2026-11-09

### Added
- An in-browser version of the app (Python runs in your browser with Pyodide; nothing is uploaded) at <https://tkaiagent123.github.io/bridge-island/online/index.html>, built by `scripts/build_web.py` in the docs workflow.

## [0.1.1] - 2026-11-09

### Added
- The documentation site is published at <https://tkaiagent123.github.io/bridge-island/> and rebuilt on every push to `main`.
- The Zenodo concept DOI (`10.5281/zenodo.24069113`, all versions), the documentation URL and the release date are in `CITATION.cff` and the README.

### Changed
- The app has a new look: a colour system with light and dark themes, an app bar and tabs, a home page in three numbered steps (choose a platform, decide what happens, run it), and restyled result dashboards.

### Fixed
- `--no-color` is accepted after the command as well as before it (`bridge-island demo aviation --no-color`).

## [0.1.0] - 2026-11-08

### Added
- The app result page is now a dashboard: headline tiles, a status board with average and peak age bars on one scale (status is an icon plus a word), the age charts, and a count of what the Bridge noticed.
- Project scaffold: packaging, tooling, CI definitions, documentation skeleton,
  release-check script.
- Core domain model: elements, units table, permitted transforms, deterministic
  clock and scheduler, event log, island/link registry.
- Simplified command/response, label-word and publish/subscribe bus models.
- Baseline platform, unique subsystem base, and the Bridge (OIU, Translator Module,
  UID, health monitor, cyber monitor) composed in one `Bridge` object.
- YAML mapping spec to generated Python module (`bridge_island.codegen`).
- Invented aviation example, baseline interface v1, with tests for guidelines G1 to G6.
- Point-to-point integration module and analysis of interface counts and change impact.
- Invented medical example (baseline v1 and v2); aviation example baseline v2.
- `bridge-island` commands: `demo`, `codegen`, `experiment`, `check-rules`.
- Four reproducible experiments: topology sweep, change impact (with Monte Carlo),
  timing and continuity, fault containment.
- Documentation site: concepts, tutorial (executed by the test suite), examples,
  experiments, design rationale and limitations, related work, API reference.
- Rate policy for subsystems that can use a higher rate than the baseline sends: `cap`
  (default) or `extrapolate` (marked estimates, bounded in time). `demo --rate-policy`.
- Scenario files and `bridge-island run`: one YAML file per reproducible run, with stall and fault
  events, JSON output, a trace CSV and a manifest with no wall-clock times.
- `bridge-island list`, `describe` (text, Markdown, Mermaid, JSON), `diff` (the real mapping change,
  measured) and `report` (one self-contained, offline, accessible HTML file).
- `--json` on the main commands (JSON on stdout, messages on stderr), `--no-color` and `NO_COLOR`,
  documented exit codes, errors rewritten for humans, help that leads with examples.
- README: statement of need, installation, example usage, community.
- A point-and-click app that opens in the browser (`bridge-island ui`, or double-click `Start-bridge-island.bat`): forms for runs, faults and stalls, scenario files, reports, guideline checks and experiments, with plain-English results and downloads. Local only, standard library only.
- `python -m bridge_island`.

- Age-of-information measures: average age over time, peak age, and time spent with data older than
  the subsystem tolerates, alongside the age at arrival; shown in the summary, report and app.
- Strict YAML loading for specs and scenarios: duplicate keys, anchors and aliases are rejected.
- `scripts/mutation_check.py`: mutation testing without extra dependencies.
- Adversarial tests: fuzzing of every parser, hostile YAML, malformed HTTP, and system-level
  invariants over random scenarios.
- Related work: anti-corruption layer, age of information, temporal-database vocabulary, design
  structure matrices, medical-device and open-avionics integration (verified citations).

### Fixed
- The local app allowed inline scripts; each page now carries a one-time nonce, and pages without a script allow none.
- The `mmHg` constant used the torr value; it now uses conventional mercury (regenerated mappings).
- Health annunciations now say which message they are about.
- A subsystem could go stale after a Bridge stall because the rate cap was measured in arrival time
  instead of source time.
- `extrapolate` produced no estimates for sources slower than about 5 Hz; the default limit is now
  1.5 source periods.
- Two copies of the app could bind the same port on Windows; the port is now exclusive and the next free one is used.
- `duration_s: .inf` (or NaN, or a huge value) hung or exhausted the simulator; scenarios are now
  validated as finite and at most one hour of simulated time.
- Non-text values in scenario fields (for example a list as the example name) crashed with a raw
  `TypeError`; they now produce a message that says what to fix.
- Unknown or malformed transforms in a spec (a bad unit, a one-element unit pair, a string where a pair
  was expected, a reversed range) crashed or were silently misread; they are now `CodegenError`s.
- A mapping that referred to a subsystem that was never attached crashed on the first datum; the
  Bridge now refuses to start and names it.
- Linear extrapolation across an angle wrapping round (359 to 1 degrees) is no longer attempted.
- The app: unexpected errors return a page and are logged instead of dropping the request; an invalid
  or oversized `Content-Length` is refused at once; connections time out; pasted YAML is parsed strictly.
- The mapping generator wrote its output before building it completely; a failed build no longer
  leaves a partial module.
