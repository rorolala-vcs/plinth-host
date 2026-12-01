"""`python Develop/Changelog`: the editor for what changed between releases.

The changelog is two files. `Develop/CHANGELOG-DETAILS.md` is the details: the file a person writes,
with one version at a time open for writing. `CHANGELOG.md` at the repository root is the summary
generated from it in the same run that changes the details. A draft says what is about to be
written; `write` merges it into the version the manifest is at, `archive` dates that version and
seals it, and `set-version` moves the manifest on to the next one.

The modules are the ones the Rust editor had, one for one: `document` and `draft` are the shapes
read, `paths` is where the files live, `manifest` is the version element, `git` is the refusal of a
rewrite over a file with changes of its own, and `errors` is every failure a command reports.
"""
