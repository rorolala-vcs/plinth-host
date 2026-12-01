using Plinth;

namespace Plinth.ExampleTodo;

/// <summary>
/// What `PlinthHost` runs when this assembly is laid under <c>application/</c> beside it.
/// </summary>
/// <remarks>
/// This is the whole of what a program built on Plinth writes: the framework cannot know where a
/// product keeps its files, and an implementation is where that answer comes from. Everything else,
/// the shell window, the docks, the preferences and the look, is the framework's.
/// <para>
/// The directory named here is this program's own, apart from the framework's default and apart from
/// any other program's, so starting the example does not write into a person's real configuration.
/// </para>
/// </remarks>
public sealed class ExampleTodoApplication : IPlinthApplication
{
    /// <summary>The values the host runs with.</summary>
    /// <remarks>
    /// Only the configuration root is named. The plugin directory and the translation directory keep
    /// the framework's defaults, which are <c>plugins/</c> and <c>i18n/</c> beside the host, and
    /// there is no program icon because the framework carries no picture of its own.
    /// </remarks>
    public PlinthOptions Options { get; } =
        new()
        {
            ConfigRoot = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Plinth.ExampleTodo"
            ),
        };
}
