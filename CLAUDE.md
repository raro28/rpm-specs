# Claude Code Instructions — rpm-specs

## What this project is

RPM spec files for Fedora, built in the raro28/wdm COPR. One subdirectory per source package.
See README.md for per-spec build details.

Target host: **Fedora 45, GNOME Shell 51.2, GTK 4.24.2** — re-derive, don't trust this
snapshot: `rpm -E %fedora`, `rpm -q gnome-shell gtk4`. (COPR builds only fedora-45,
independent of the host release.)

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

- State only analytically verified facts. Back every claim with evidence — a command's
  output, a file's contents, an engine/build result — never memory, assumption, or
  "should work."
- Reproduce it: build it (`mock` exit 0), parse it (real GTK engine), diff it against ground
  truth (`gresource extract`), grep the actual compiled output. A plan is not a result.
- Derive from the reference implementation present on this host (its live GNOME/GTK, not a
  pinned version) — not from training data or upstream READMEs.
- When something is unverified or unverifiable (e.g. live pixel rendering), say so
  explicitly; never imply it was checked.
- Prefer upstream/fork fixes you can verify over hand-authored guesses; if you must author a
  fix, prove it with the engine/build before claiming it works.

## Build & verify loop

- Target = the host's current Fedora release; build in a clean chroot for it.
- Flow: `spectool -g -R <spec>` → `rpmbuild -bs <spec>` →
  `mock -r fedora-$(rpm -E %fedora)-x86_64 <srpm>`. Output in
  `/var/lib/mock/fedora-$(rpm -E %fedora)-x86_64/result/`.
- Patch basenames collide across specs: five specs each ship `gnome50-selectors.patch`,
  three ship `fix-dangling-symlinks.patch`. `~/rpmbuild/SOURCES/` is flat, so
  `cp */*/*.patch ~/rpmbuild/SOURCES/` silently overwrites and a spec builds against
  another's patch — it fails as a bogus "hunk FAILED", not as a staging error.
  Stage and build **one spec at a time**.
- mock reads `~/rpmbuild/SOURCES/` (the `spectool` step populates URL sources); stage
  local patches there first (`cp <dir>/*.patch ~/rpmbuild/SOURCES/`).
- Lint gate: `rpmlint -c rpmlint.toml */*/*.spec` must report `0 errors, 0 warnings`
  before work is done.

## Spec conventions

- Downstream patch / packaging change → bump `Release`, keep upstream `Version`.
  Change `Version` only when the upstream source changes.
- Use `%autosetup -p1` (not `%setup`) when `PatchN:` is present.
- `%changelog`: escape macros as `%%` (e.g. `%%autosetup`); entry header
  `* Day Mon DD YYYY Name <email> - VERSION-RELEASE`.
- Patch files live in the spec's subdirectory, named by purpose.

## Keep README.md in sync

When a spec changes, update README.md in the same change, then re-check the lint
gate. Spots that drift:

- Specs table — `Version-Release` and "what it ships".
- The per-spec build section — staged sources and the `<srpm>` filename.
- Quick-reference table — local/URL sources.
- Linting section — `%check`/filter counts.

## Document hygiene

Docs (this file, README, the `docs/` reference files, design notes) hold **current truth or
explicitly-marked WIP only** — never "we said X, now Y" deliberation history. When something
changes, rewrite in place.

Specs and plans under `docs/superpowers/` are committed. Once executed they are historical,
read-only records: do not edit them to match later changes. Current truth lives in this file,
README and the `docs/` reference files.

## Working conventions

- **Operator decides scope.** No "while I'm here" additions — any feature, dependency, or
  refactor beyond the task goes in only when asked. Suggest with rationale + cost; never assume.
- **No embedded scripts:** do not embed one language inside another via heredocs or inline
  strings. Extract logic to a named file and invoke it. Single-line invocations are fine.
- **Propagate fixes:** when fixing a defect, grep the tree for the same pattern. Local
  correctness is not global correctness.
- **Style:** terse and factual in code, comments, and commits. Match the surrounding file's
  brevity and idiom. Keep edits minimal.
- In spec files and `%changelog` entries: no marketing, no hedging, no restating the obvious.
  State what changed and why in as few words as the fact needs.

## Environment

An **`rtk` hook** rewrites shell commands. When you need raw, unfiltered output (a valid
applyable diff, exact `ls`/`find` results), run it via `rtk proxy <cmd>`.

- Generate patches with `rtk proxy git diff` — plain filtered output is not a valid
  applyable diff.

## Git

- Commit or push only when explicitly asked.
- Working branch `develop`; PRs go `develop` → `main`.
- Commits are `<package>: <version-release> (<what>)` for spec changes (e.g.
  `mural: 2.1.0-1 (default wallpaper row)`), `<package>: <what>` for older-style spec
  commits (e.g. `llama.cpp: bump to upstream b10333`), and `docs: <what>` for documentation.
- `main` is protected: merges need one non-self approval (admins may bypass the review
  only); no CI, so no required status check. Push changes through a PR.
- Post-merge cleanup only for branches you created or were asked to merge: prove merged-ness
  (branch tip is an ancestor of `develop`), then delete with `git branch -d` (safe),
  never `-D`.

## Reference docs

Detail that a session needs only for a specific task (not auto-loaded — read on demand):

- [docs/vinceliuice-gtk-themes.md](docs/vinceliuice-gtk-themes.md) — GNOME 50 coverage, `%check`
  and ground-truth sources for the colloid/fluent/orchis/qogir/whitesur GTK theme specs.
