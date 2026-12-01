# 0.20.0 (Unreleased)

## Feature

### 1. [`Plinth`] [`Startup`] Start the shell from one call

`Plinth.Host.Run` is the whole of what a program built on Plinth does: it installs the crash hook,
takes the one running copy, loads the configuration and the plugins, starts the toolkit, and writes
the report a run that ends badly leaves behind. What a program supplies is its `IPlinthApplication`
and, if it draws a crash window, one call that shows a report.

`PlinthHost` is now a program of a line over it, and the implementation laid under `application/`
beside a program is still found by the same entry, so nothing a program does has to change.

### 2. [`Samples`] [`Plinth.ExampleTodo`] Ship an example program with a plugin in it

`Samples/Plinth.ExampleTodo` is a program rather than a plugin alone: `Application` hands its own
`IPlinthApplication` to `Plinth.Host.Run`, and `Plugin` is the plugin it ships with, laid into
`plugins/` beside it by the build. Two docks over one list of todos, small enough to read in one
sitting: a list that adds and removes, and the title and notes of the one being looked at.

# 0.19.0 (2026-12-01)

## Bugfix

### 1. [`Plinth`] [`i18n`] Name the window after the framework rather than the product it came from

The two title keys said `Rorolala Desktop`, a name this framework answers before any implementation
is read. They say `Plinth` now, which is what a window of a framework with no product in it is, and
the design-time title in the markup says the same.

## Refactor

### 1. **\[BREAKING!\]** Extract the host from RorolalaVCS

`Plinth`, `Plinth.Contract` and `PlinthHost` leave `modules/plinth-host` and sit at the repository
root, with the four `Utilities` projects, the suite and its fixture plugins. What is not the host,
which is the product, its plugins, its launcher and the command line, stays in `rorolala-vcs`.
