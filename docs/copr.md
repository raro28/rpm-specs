# COPR

How the raro28/wdm COPR builds the specs in this repo: SCM/rpkg package setup, build-time network access, and checking a published build.

All 17 packages build by **SCM/rpkg**, not from uploaded SRPMs: each clones
`https://github.com/raro28/rpm-specs` at `main` and builds
`<subdirectory>/<spec-name>.spec`. A merge to `main` is therefore what a rebuild
picks up (build and lint locally on the change's branch, merge its PR, then trigger
the build), and **moving a spec's directory breaks that package** until it is
re-pointed:

```bash
copr-cli add-package-scm raro28/wdm --name <pkg> \
  --clone-url https://github.com/raro28/rpm-specs --commit main \
  --subdir <category>/<spec-dir> --spec <spec-name>.spec --type git --method rpkg
copr-cli build-package raro28/wdm --name <pkg> --nowait   # auto_rebuild is off
```

(`edit-package-scm` takes the same arguments for an existing package.)

The chroot matches `mock -r "fedora-$(rpm -E %fedora)-x86_64"` with **one deliberate difference**:
the project has `enable_net` set, so COPR builds have network access and local mock
does not. Only `apps/amdgpu_top` relies on it — it resolves Rust crates at build
time — and locally that one needs `mock --enable-network`. Everything else builds
identically in both.

After a build succeeds, use `dnf --refresh` to see it: on dnf5 neither
`dnf clean metadata` nor `dnf makecache` invalidates the cached repodata, so
`dnf -q --refresh repoquery --repo=raro28-wdm <pkg>` is what confirms publication.
