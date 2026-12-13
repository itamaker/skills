---
lessons:
  - id: dw-001
    added: 2026-11-23
    status: active
  - id: dw-002
    added: 2026-11-23
    status: active
  - id: dw-003
    added: 2026-11-23
    status: active
  - id: dw-004
    added: 2026-11-23
    status: active
  - id: dw-005
    added: 2026-11-24
    status: active
  - id: dw-006
    added: 2026-11-24
    status: active
  - id: dw-007
    added: 2026-11-24
    status: active
  - id: dw-008
    added: 2026-11-30
    status: active
  - id: dw-009
    added: 2026-11-30
    status: active
  - id: dw-010
    added: 2026-11-30
    status: active
  - id: dw-011
    added: 2026-11-30
    status: active
  - id: dw-012
    added: 2026-11-30
    status: active
  - id: dw-013
    added: 2026-11-30
    status: active
  - id: dw-014
    added: 2026-12-07
    status: active
  - id: dw-015
    added: 2026-12-13
    status: active
  - id: dw-016
    added: 2026-12-14
    status: active
---

# Deliver-worker lessons

General lessons for the deliver-worker role. Read at entry,
before starting work. Protocol: [lessons.md](../lessons.md).

## [dw-001] Try the provider's API or CLI before concluding a release is broken

- Trigger: A published release asset's plain download URL fails.
- Pattern: Concluding the asset is missing or the release is broken.
- Do instead: Try the provider's API or CLI download for the same asset before concluding anything about the release.
- Why: A plain-URL failure can be an egress or proxy quirk; the API path exercises a different route to the same bytes.

## [dw-002] A lane's new dependency is re-resolved in every module that shares the graph

- Trigger: A lane adds a dependency to one module of a multi-module repo.
- Pattern: Assuming the other modules still build and discovering the breakage only at packaging time.
- Do instead: Re-resolve dependencies and build every module that shares the module graph before packaging.
- Why: A new dependency can enter another module's graph through a shared workspace directive, and the failure surfaces only when that module is built.

## [dw-003] Re-verify the build toolchain after an environment replacement

- Trigger: Building or packaging after the environment has been replaced.
- Pattern: Starting the build assuming the toolchain survived, because the workspace files look unchanged.
- Do instead: Re-verify the build toolchain and required dev packages exist before starting the build/packaging steps; reinstall first if they are gone.
- Why: An environment replacement wipes installed system packages as well as running processes, so the failure appears mid-ship instead of at setup.

## [dw-004] Verify a shared resource is free before judging the product

- Trigger: A step needs a shared resource (a display, a port).
- Pattern: Running the step and reading its failure as a product defect.
- Do instead: Verify the resource is free first — check for a stale holder — and free it or pick another before judging the product.
- Why: Shared resources outlive the processes that used them.

## [dw-005] Verify a synced copy with diff before trusting it

- Trigger: Syncing an installed or deployed copy from a source tree.
- Pattern: Using a destructive sync (delete mode) with a filter set, and assuming the result matches the source.
- Do instead: Copy from the source without delete mode, or first prove the filter set with a dry run; then diff the target against the source and confirm zero unexpected differences before running anything from it.
- Why: A sync that deletes is indistinguishable from a successful sync until something reads the missing file, and by then the damage looks like a defect in the target.

## [dw-006] Merge from the target checkout, not a side worktree

- Trigger: A delivery step must merge a feature branch into the target branch.
- Pattern: Attempting the merge from a side worktree, leaving the target checkout's index stale (phantom staged changes).
- Do instead: Run the merge with the target branch checked out; keep all other work out of that checkout.
- Why: The merge records correctly and the target checkout stays clean for verification.

## [dw-007] Restrict a version bump to live version declarations

- Trigger: A release bump rewrites version strings mechanically across files.
- Pattern: The rewrite also touches historical mentions of past versions, corrupting the record.
- Do instead: Restrict the rewrite to live version declarations; revert any historical mention it touched. Verify by reading every changed hunk in documentation, not by count alone: when the same historical line is rewritten by every bump, the file and line counts match the previous bump exactly while the corruption repeats.
- Why: History must keep referring to the release it happened in.

## [dw-008] Do not downgrade a security-patched library to satisfy a dependency install

- Trigger: A package manager refuses to install a build dependency because the installed library carries a local security patch newer than the packaged version.
- Pattern: Downgrading the installed library to the packaged version so the install proceeds, stripping the security patch.
- Do instead: Extract the dependency's files without touching the installed library or the package database, and when a later check fails, read its diagnostic output to find the transitive piece still missing.
- Why: The downgrade silently removes a security fix for the sake of a build dependency that can be satisfied without touching the library.

## [dw-009] A release record names the release commit, not the newest commit at write time

- Trigger: Recording which commit a release or tag points at, after further commits have landed.
- Pattern: Writing down the commit that happens to be current when the record is written.
- Do instead: Name the commit the release was cut from — the version-bump commit the tag points at — not any later documentation commit.
- Why: A record that names a later commit misstates what was shipped, and every later audit reads the wrong commit.

## [dw-010] After an environment replacement, restore the full build-dependency closure, not just the top-level packages

- Trigger: A desktop/native build fails on missing pkg-config modules after an environment replacement wiped the extracted -dev files.
- Pattern: Re-extracting only the previously cached top-level -dev packages and re-running the build.
- Do instead: Iterate `pkg-config --cflags --libs` on the top-level modules to closure, downloading and extracting each missing leaf (including stub packages whose real files live in a differently-named package), and cache every downloaded .deb in the workspace for the next replacement. Also reinstall the runtime libraries the build links against — they are not part of the base image either.
- Why: The closure is much larger than the top-level list (this round: 10 cached debs, ~20 more leaves), and each re-run of the build discovers only the next missing leaf. Caching the whole closure turns the next replacement into one extraction pass.

## [dw-011] A script that uses bash-only features must be run with bash, not sh

- Trigger: Running a `.sh` script with `sh`.
- Pattern: The script dies immediately with `set: Illegal option -o pipefail` — it uses bash-only options (`set -euo pipefail`) behind a `.sh` extension.
- Do instead: Check the script's options and shebang first, and run it with `bash` when it needs bash-only features.
- Why: The failure looks like a broken script, not a wrong interpreter, and costs a debug cycle on every fresh checkout.

## [dw-012] Probe a dependency with its authoritative check, not a guessed file path, before restoring it

- Trigger: After an environment replacement, checking whether a build dependency survived by looking for a header file at a guessed path.
- Pattern: Concluding the dependency is gone because the guessed file is missing — the library may simply have no such header; its real umbrella header lives elsewhere.
- Do instead: Verify with the package's own query that resolves the full dependency closure (for example the pkg-config existence check) and the real header paths before restoring anything from the cache.
- Why: A wrong probe triggers a needless restore (downloads, extraction, risk of touching unrelated packages) for files that were never missing.

## [dw-013] Gate a restored dependency on the check that resolves its whole closure, not on a version print

- Trigger: After an environment replacement, checking whether a build dependency is back by asking for its version.
- Pattern: Trusting `pkg-config --modversion` (or any version print) — it answers for the named package alone and succeeds while a transitive requirement is still missing.
- Do instead: Gate on the check that resolves the whole closure (`pkg-config --exists` for pkg-config modules) and iterate on its missing-package errors until it passes.
- Why: The version print proves the top package exists; only the closure check proves the compiler can use it, and the gap costs one failed build per missing leaf.

## [dw-014] Point a package build at the same home-disk temp dirs as the test runs

- Trigger: Packaging or building after an environment replacement, where test runs already use home-disk temporary directories.
- Pattern: Invoking the package script with no temp-dir override, so the build cache defaults to the small system temp filesystem and dies with "no space left on device".
- Do instead: Export the same home-disk temp directories for the package invocation as for the test runs, creating them first, and treat a disk-space build failure as a temp-dir problem before suspecting the code.
- Why: The build cache is larger than test binaries, so the same small temp filesystem that fits tests still fills under a build — and the error reads as a build defect, not a location defect.

## [dw-015] Check the tree for build-tool side effects after packaging

- Trigger: A package or release build has just finished successfully.
- Pattern: Treating the release as done without looking at the working tree, while the build tool has rewritten module or lock files (for example recording new transitive dependencies) and left them uncommitted.
- Do instead: Run a status check immediately after packaging; if build tools modified tracked files, review the diff and commit the legitimate dependency records so the repository matches what shipped.
- Why: The shipped artifact was built against the rewritten files; leaving them uncommitted makes the next checkout differ from the release and the next build re-derive or fail on the mismatch.

## [dw-016] A vulnerability scan may need a toolchain upgrade, not just dependency bumps

- Trigger: A vulnerability gate fails and the fix is planned as dependency version bumps.
- Pattern: Bumping the flagged dependencies and re-running, only to find standard-library findings remain because they are pinned to the compiler/toolchain version, not to any module.
- Do instead: Read the full finding list before planning: separate module findings (fixed by bumps) from standard-library findings (fixed only by upgrading the toolchain), and schedule both; verify the new toolchain artifact against the publisher's checksum before installing it.
- Why: The scan reports one list but two different owners; fixing only the module half leaves the gate red at ship time, when the toolchain upgrade is least convenient.
