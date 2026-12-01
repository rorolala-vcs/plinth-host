# changelog

## Introduction

Edits the changelog, recording what changed in `Develop/CHANGELOG-DETAILS.md`, generating `CHANGELOG.md` from it, and moving the version `Plinth.Contract` states, and is reached as `python Develop/Changelog`.

## Boundary

It owns the details, the generated summary, and the `<Version>` of `Plinth.Contract/Plinth.Contract.csproj`. It does not publish a release or write its body, and it does not decide whether a change needs an entry. The `<Version>` element is the only version it knows: a project that states its own is not moved with it. Its output is neither translated nor given a table of contents.
