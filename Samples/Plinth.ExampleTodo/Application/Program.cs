using Plinth;

namespace Plinth.ExampleTodo;

/// <summary>
/// Starts this program: the shell, over the answers this assembly supplies.
/// </summary>
/// <remarks>
/// This is the whole of what a program built on Plinth writes. The implementation is handed over
/// rather than laid in a directory beside the program, which is the other way to say the same thing,
/// and what is left is the framework's: the one running copy, the configuration, the plugins, the
/// window, and the report a run that ends badly leaves behind.
/// </remarks>
internal static class Program
{
    /// <summary>Runs the shell.</summary>
    /// <param name="args">What the program was started with, passed on unchanged.</param>
    /// <returns>The code the run ends with.</returns>
    [STAThread]
    public static int Main(string[] args) => Host.Run(new ExampleTodoApplication(), args);
}
