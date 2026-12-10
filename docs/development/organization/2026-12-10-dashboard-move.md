# Standalone dashboard checkout move

On 10 December 2026 the owner requested a descriptive website folder name. The directory moved from `Website/` to `Immortals-dashboard/`, matching the standalone GitHub repository. The embedded Git repository, ignored deployment configuration, local runtime and dependencies moved with the directory. Its pre-move commit was `f58db5cf7124211bbfd3413740aff2b71e6a7807`.

The parent tracks a Git submodule at the new path. Its logical name remains `Website` so existing clones can reuse the same submodule object database. The remote and Vercel root are the standalone repository. Active navigation, project guidance and local checks use the new path. Historical releases and dated log entries preserve the name used at the time.

For a fresh checkout, use `git clone --recurse-submodules`. In an existing clone, save local website work before pulling the parent and running `git submodule sync` and `git submodule update --init --recursive`. A separately cloned dashboard can be moved intact to the new path. Recover the previous layout by reverting the parent change and moving the independent local checkout back to its recorded source path.
