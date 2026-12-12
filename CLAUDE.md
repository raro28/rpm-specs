# Claude Code Instructions — rpm-specs

## What this project is

RPM spec files for Fedora, built in the raro28/wdm COPR. One directory per source package,
grouped as `<category>/<spec-dir>/` (`apps/`, `icons/`, `kernel/`, `themes/`).
See docs/building.md for per-spec build details.

Target host: **Fedora 45, GNOME Shell 51.2, GTK 4.24.2** (snapshot; re-derive with
`rpm -E %fedora`, `rpm -q gnome-shell gtk4`). COPR builds only fedora-45, independent of
the host release.

## Chat format

These rules bind your replies and any document you write or edit, equally.

- Only hard verified facts. Analytically verify any claim before stating it.
- No assumptions, no hypotheticals. If one is unavoidable, mark it visibly as such.
- Verify against the code and a real run on this host — not prior knowledge or stale docs.
- No silent scope: report what you ran, what passed, and what you skipped.
- Not chatty. State facts directly — no narrative framing, preamble, or filler.
- Avoid antithesis prose ("not X, but Y"; "it isn't this, it's that"). State the fact once.

## Verify, don't assert — applied to this repo

"Verified" means reproduced on this host, not "the build passed".

- Evidence means a command's output, a file's contents, or an engine/build result.
- Reproduction: build (`mock` exit 0), parse (real GTK engine), diff against ground truth
  (`gresource extract`), grep the actual compiled output. A plan is not a result.
- Ground truth is the GNOME/GTK installed on this host (live, no pinned version).
- Unverifiable items (e.g. live pixel rendering) are reported as unverified.
- Prefer upstream/fork fixes you can verify over hand-authored guesses; if you must author a
  fix, prove it with the engine/build before claiming it works.

## Build & verify loop

- Target = the host's current Fedora release; build in a clean chroot for it.
- Flow: `spectool -g -R <spec>` → `rpmbuild -bs <spec>` →
  `mock -r fedora-$(rpm -E %fedora)-x86_64 <srpm>`. Output in
  `/var/lib/mock/fedora-$(rpm -E %fedora)-x86_64/result/`.
- Patch basenames collide across specs: six specs each ship `gnome50-selectors.patch`,
  three ship `fix-dangling-symlinks.patch`. `~/rpmbuild/SOURCES/` is flat, so
  `cp */*/*.patch ~/rpmbuild/SOURCES/` silently overwrites and a spec builds against
  another's patch; the build fails with a bogus "hunk FAILED" while staging reports no error.
  Stage and build **one spec at a time**.
- mock reads `~/rpmbuild/SOURCES/` (the `spectool` step populates URL sources); stage
  local patches there first (`cp <dir>/*.patch ~/rpmbuild/SOURCES/`).
- Lint gate: `./scripts/lint.sh` (`rpmlint -c rpmlint.toml */*/*.spec`) must report
  `0 errors, 0 warnings` before work is done. CI (`.github/workflows/ci.yml`, job `lint`)
  runs it in a `fedora:45` container on pull requests and pushes to `main`.
- Lifecycle: branch off `main` → change the spec → local mock build and lint gate on the
  branch → PR → merge to `main`. The merge triggers the COPR build: a GitHub push webhook
  rebuilds, from `main`, each package whose directory the pushed commits touched
  ([docs/copr.md](docs/copr.md)). Follow it with `copr-cli list-builds raro28/wdm`,
  `copr-cli watch-build <id>` and `dnf -q --refresh repoquery --repo=raro28-wdm <pkg>`.

## Spec conventions

- Downstream patch / packaging change → bump `Release`, keep upstream `Version`.
  Change `Version` only when the upstream source changes.
- Use `%autosetup -p1` (not `%setup`) when `PatchN:` is present.
- `%changelog`: escape macros as `%%` (e.g. `%%autosetup`); entry header
  `* Day Mon DD YYYY Name <email> - VERSION-RELEASE`.
- Patch files live in the spec's subdirectory, named by purpose.

## Keep README.md and docs in sync

When a spec changes, update README.md and the docs it points to in the same change, then
re-check the lint gate. Spots that drift:

- README.md specs table — `Version-Release` and "what it ships".
- docs/building.md per-spec build section — staged sources and the `<srpm>` filename.
- docs/building.md quick-reference table — local/URL sources.
- docs/linting.md — `%check`/filter counts.

## Document hygiene

Docs (this file, README, the `docs/` reference files, design notes) hold **current truth or
explicitly-marked WIP only** — never "we said X, now Y" deliberation history. When something
changes, rewrite in place.

Specs and plans under `docs/superpowers/` are committed as historical records. Once executed,
later plans, executions and audits leave them untouched unless they are relevant to the work at
hand. Current truth lives in this file, README and the `docs/` reference files.

## Working conventions

- **Operator decides scope.** No "while I'm here" additions — any feature, dependency, or
  refactor beyond the task goes in only when asked. Suggest with rationale + cost; never assume.
- **No embedded scripts:** do not embed one language inside another via heredocs or inline
  strings. Extract logic to a named file and invoke it. Single-line invocations are fine.
- **Propagate fixes:** when fixing a defect, grep the tree for the same pattern. Local
  correctness is not global correctness.
- **Style:** terse and factual in code, comments, and commits. Match the surrounding file's
  brevity and idiom. Keep edits minimal.
- In spec files and `%changelog` entries: no marketing, no hedging, no restating the
  obvious; state what changed and why.

## Environment

An **`rtk` hook** rewrites shell commands. When you need raw, unfiltered output (a valid
applyable diff, exact `ls`/`find` results), run it via `rtk proxy <cmd>`.

## Git

- Commit or push only when explicitly asked.
- Default branch `main`; one branch per change (`feat/*`, `fix/*`, `docs/*`), PR to `main`.
- Spec commits: `<package>: <version-release> (<what>)`, e.g.
  `mural: 2.1.0-1 (default wallpaper row)`; `<package>: <what>` also occurs, e.g.
  `llama.cpp: bump to upstream b10333`. Documentation: `docs: <what>`.
- `main` is protected: merges need the `lint` check green (no bypass) and one non-self
  approval (admins may bypass the review only). Push changes through a PR.
- Post-merge cleanup only for branches you created or were asked to merge: prove merged-ness
  (branch tip is an ancestor of `main`), then delete with `git branch -d` (safe), never `-D`.

## Reference docs

Detail that a session needs only for a specific task (not auto-loaded — read on demand):

- [docs/building.md](docs/building.md) — host setup, common build workflow, per-spec build
  instructions, quick reference of local sources.
- [docs/linting.md](docs/linting.md) — rpmlint gate, repo-local filters, `%check` gates.
- [docs/copr.md](docs/copr.md) — COPR SCM/rpkg setup, build-time network access, checking a
  published build.
- [docs/vinceliuice-gtk-themes.md](docs/vinceliuice-gtk-themes.md) — GNOME 50 coverage,
  `%check` and ground-truth sources for the colloid/fluent/mactahoe/orchis/qogir/whitesur GTK theme
  specs.
