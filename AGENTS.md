# Role

Act as a professional Rorolala VCS developer working on `Plinth`.

- `Plinth` is the desktop host: the Avalonia shell window, the docking tree and the five layouts, the preferences and the look, the plugin boundary, the single instance and the crash report.
- `Plinth.Contract` is the surface a plugin compiles against, which is also the version a plugin is checked against.
- `PlinthHost` is the program that runs the shell over an implementation laid beside it, in `application/`.
- `Utilities/` holds the four projects the shell is dressed by: the translations, the face, the menus and the system icons.
- `Tests/` holds the suite that drives the shell, and the fixture plugins it loads.
- `Samples/Plinth.ExampleTodo` is a plugin written to be read: two docks over one list of todos, built against the contract and nothing else.
- `Develop/Changelog` is the editor of what changed between releases.

This repository is the framework alone. `RorolalaDesktop`, its plugins and the command line live in `rorolala-vcs`, which is the implementation of this boundary rather than part of it.

## Language

Answer in the user's language, never the other.

## Comments and docs

- Comments state WHY, never WHAT: why something is or is not done, and what constrains it.
- Code comments and docs: English, imperative or present tense, present only, never history.
- Public items need docs: a project that publishes a surface sets `GenerateDocumentationFile`, and with warnings as errors a public item without a comment fails the build. A type a plugin author reads says what it is for and what it may not do.

### README

- A project's README states only its `## Introduction` (what it is for) and its `## Boundary` (what it does not handle, and which project does). The root `README.md` is `Plinth`'s.

### Escapes

Mark every escape with its reason: what it bypasses, why it holds, and when it can go.

- `// SAFETY:` in `unsafe`, and the interop calls that pin a `DllImport`.
- `// UNWRAP:` above an `!` a reader could think may throw.
- `// WORKAROUND:` above a detour, naming what it goes around.

## Search

- **Required:** use `git grep` by default. It reads only tracked paths from the index and never walks untracked or ignored trees, so `bin`, `obj` and `THIRD_PARTY` cannot be scanned. That is structural proof, not a glob that can be miswritten.
- Set the tool timeout to 20s or less. A search that needs more is too broad: narrow it.

```sh
git grep -n -e 'IPlinthApplication' -- ':(glob)Plinth/**/*.cs'
git grep -n -e 'DockSide' -- ':(glob)Plinth.Contract/**/*.cs'
```

## Text and punctuation

Text a person reads at run time, under `Plinth/i18n/` and `Utilities/DesktopI18n/`, and anything the window draws, uses only the sentence punctuation below. Code, comments and developer docs are outside the closed list, but the banned symbols apply to every newly written sentence anywhere.

- Runtime sentence punctuation:
  - Chinese: `：` `，` `。` `、` `“` `”` `；` `！` `？`
  - English: `:` `,` `.` `"` `;` `!` `?`
- Banned in every new sentence: the dash family (`—`, `——`, `–`, `‒`, `―`, `−`, `⸺`, `⸻`) and decorative marks (`…`, `·`, `•`, `〜`, `～`, and the like).
- Backticks wrap code, identifiers, paths and commands in pairs. Markdown markers, brackets, parentheses and in-word hyphens or apostrophes are not sentence punctuation.

## Dependencies

- Avalonia is the toolkit, pinned at 12.1.3 in every project that names it. A different version in one project is a second copy of `Control` that the host's tree cannot hold.
- A package goes in the project that reads it, with the reason beside it, as every `PackageReference` in the three projects does.
- `Plinth.Contract` names Avalonia because a plugin manipulates controls directly; nothing else of the framework's reaches a plugin.

## Layering

- `Plinth.Contract`: the names a plugin compiles against. It depends on Avalonia and on nothing else here.
- `Plinth`: the framework, which depends on the contract and on the four `Utilities` projects.
- `PlinthHost`: the program, which depends on the framework and on the face its crash window is drawn in. It reads an `IPlinthApplication` from `application/` beside itself and carries no implementation of its own.
- `Utilities/`: the translations, the face, the menus and the system icons. Anything may depend on them; they do not depend on the framework.
- `Tests/DesktopPlugins/`: fixture plugins, each a real assembly that compiles against the contract alone. `Tests/DesktopHost/` drives the shell and its own types, not only the contract.
- `Samples/Plinth.ExampleTodo/`: the example, which compiles against the contract and the translations and depends on nothing else here. A change that needs an example of a plugin boundary changes it, rather than adding a second one.
- `Develop/Changelog/`: the changelog editor, which belongs to no project and is run as `python Develop/Changelog`.
- `Develop/Fonts/`: the one fetch the tree needs, the face the programs are drawn in, which is not carried here.

A host with no `application/` beside it runs the same shell with no plugins: that is the state this repository is in, and a change that needs an implementation to work needs a fixture plugin instead.

## Before writing code

- Check the tree first: `git --no-optional-locks status --short`, then the branch. Work on `wip/<name>` or `fix/<name>` off `main`.
- Merge, squash or rebase fast-forward only: `main` stays linear.

## Checks

- The gate is `dotnet build Plinth.sln` and `dotnet test Plinth.sln`; both must be clean, and a warning fails the build because of `Directory.Build.props`.
- The stricter tier is a second pass, on the projects a change touches: `dotnet msbuild Plinth.sln -t:Rebuild -warnAsError -p:AnalysisMode=All`. Every diagnostic is an error, and `.editorconfig` excuses each rule it excuses with its reason.
- The window tests need the face the programs are drawn in: `THIRD_PARTY/Fonts/NotoSans`, the Noto Sans files at the pinned commit, which are not carried by the repository. `python Develop/Fonts/fetch.py` fetches them, and without them a test that draws text fails on the font, not on what it checks.
- The example under `Samples/Plinth.ExampleTodo` runs as a program of its own: `python Develop/Fonts/fetch.py`, then `dotnet run --project Samples/Plinth.ExampleTodo/Application`.
- `python -m unittest discover -s Develop/Changelog/test -t Develop` checks the changelog editor.
- All four run on every push, on Windows and Linux, in `.github/workflows/ci.yml`, which fetches the face before it builds.

## The version

- `Plinth.Contract/Plinth.Contract.csproj` states the version a plugin was built against, and the host compares a plugin's manifest with it before loading.
- That `<Version>` is the repository's version: raise it when the contract's surface changes, and move it with `python Develop/Changelog set-version <VERSION>`.

## Changelog

- `Develop/CHANGELOG-DETAILS.md` is the details a person writes; `CHANGELOG.md` at the root is generated from it.
- `python Develop/Changelog write-reset` writes the draft, `write` merges it into the open version, `render-summary` regenerates the summary after a hand edit, and `archive` dates and seals the open version.
- A command refuses to rewrite a file that already has changes of its own unless `--allow-dirty` is passed.
- `.agents/skills/changelog-entry/SKILL.md` decides when an entry is needed and what its scope is; load it before recording a change to what ships.

## Mechanics

- stdout is the contract; errors and progress go to stderr.
- Temporary files start with `__`, stay in the repository root, and are deleted once used. `.gitignore` covers them.
- Do not assume the layout: each project writes its output and intermediate files to its own `bin` and `obj`, and `.gitignore` keeps both out of the tree.
- Build what you claim. A change to the contract or the framework is checked with `dotnet build Plinth.sln`, and a change to behaviour with `dotnet test Plinth.sln`.
