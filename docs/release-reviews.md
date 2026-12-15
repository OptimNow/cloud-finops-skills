# Release reviews

One line for each release: which code was reviewed, from which commit to which, and
what the review concluded. The next review starts from the tag of the last release in
this table.

A review covers the code and supply-chain files changed in the range, with two local
reviews: `/code-review high` for correctness, and a security reviewer with a written
checklist. Markdown is listed and not reviewed. The line is written by `/release-review`
(`.claude/skills/release-review/`) and merges with the release pull request, whose body
carries the same verdict with the counts by level. How the review works, what blocks a
release and why: [`DESIGN.md`](DESIGN.md), "Release review".

The detail of a finding is not in this file, in a pull request or in a commit: it stays
in the maintainer's private report until its fix is released.

| Release | Range reviewed | Date | Effort | Verdict |
| :- | :- | :- | :- | :- |
| 1.60.0 | `v1.59.0..b30396c` | 2026-12-15 | high | **Clear** (Blocking 0, Important 7, Nit 13) |
