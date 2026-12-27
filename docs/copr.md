# COPR

How the raro28/wdm COPR builds the specs in this repo: SCM/rpkg package setup, auto-rebuild on merge, build-time network access, and checking a published build.

All packages build by **SCM/rpkg**, not from uploaded SRPMs: each clones
`https://github.com/raro28/rpm-specs` at `main` and builds
`<subdirectory>/<spec-name>.spec`. A merge to `main` is therefore what a rebuild
picks up (build and lint locally on the change's branch, then merge its PR), and
**moving a spec's directory breaks that package** until it is re-pointed:

```bash
copr-cli add-package-scm raro28/wdm --name <pkg> \
  --clone-url https://github.com/raro28/rpm-specs --commit main \
  --subdir <category>/<spec-dir> --spec <spec-name>.spec --type git --method rpkg \
  --webhook-rebuild on
copr-cli build-package raro28/wdm --name <pkg> --nowait   # manual rebuild
```

(`edit-package-scm` takes the same arguments for an existing package.)

## Auto-rebuild on merge

All packages have auto-rebuild (`--webhook-rebuild on`), and the GitHub repo has a push
webhook (push events only) to COPR's GitHub endpoint
`https://copr.fedorainfracloud.org/webhooks/github/59541/<secret>/`. On a push, COPR
rebuilds a package only when its committish (`main`) is a suffix of the pushed ref and a
file under its subdirectory was added, removed or modified by the pushed commits; it builds
the pushed commit. A merge that touches no spec directory starts no build. Pull requests
do not trigger builds.

The secret is the project's webhook secret. `copr-cli new-webhook-secret raro28/wdm`
replaces it; the GitHub webhook URL must then be updated
to the new value.

The chroot matches `mock -r "fedora-$(rpm -E %fedora)-x86_64"` with **one deliberate difference**:
the project has `enable_net` set, so COPR builds have network access and local mock
does not. `apps/amdgpu_top` (resolves Rust crates) and `apps/llama.cpp` (its Vulkan
backend fetches Shaderc) rely on it — locally those two need `mock --enable-network`.
Everything else builds
identically in both.

After a build succeeds, use `dnf --refresh` to see it: on dnf5 neither
`dnf clean metadata` nor `dnf makecache` invalidates the cached repodata, so
`dnf -q --refresh repoquery --repo=raro28-wdm <pkg>` is what confirms publication.
