# ExampleTodo

## Introduction

An example program built on `Plinth`, with its plugin in the same directory: two docks over one list of todos, small enough to read in one sitting and complete enough to show the whole boundary.

`Application/` is the program. It is what every program built on Plinth writes, which is an `IPlinthApplication` saying where its files live, and a call to `Plinth.Host.Run` that starts the shell over it. Everything else, the window, the docks, the preferences, the look, the single running copy and the report a run that ends badly leaves behind, is the framework's.

`Plugin/` is the plugin that ships with the program. It says what it is in a manifest, registers its own translations, registers two docks, and stops there. The list dock draws the todos and carries the two commands that change the list; the details dock writes the title and the notes of the one being looked at. Both read one store, made once by the plugin, so the two always agree about what a todo is.

## Boundary

It is an example and not a product: the todos are kept in memory and are gone when the program ends, nothing is read from or written to a file, and the two docks have no settings of their own. Saving them belongs to the plugin that has something to save, and what a dock remembers between runs is the host's `IDockState`, which this example does not use.

## Running it

The face the programs are drawn in is not carried by the repository, so fetch it once:

```
python Develop/Fonts/fetch.py
```

Then run the program:

```
dotnet run --project Samples/Plinth.ExampleTodo/Application
```

Its configuration is kept under `Plinth.ExampleTodo` in the platform's local application data, apart from any other program's, so running the example never writes into a real one. Both docks are in the `Window` menu when the window is up.

## Writing your own

A program is that `Program.cs` and that `IPlinthApplication`: name where your files live, hand it over, and the shell is yours. A plugin is the manifest, the translations it registers, and the docks it registers, compiled against `Plinth.Contract` and nothing else.
