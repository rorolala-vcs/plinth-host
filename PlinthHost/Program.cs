using Plinth;

namespace PlinthHost;

/// <summary>
/// Starts the shell over the implementation laid beside this program, and reports a run that ends
/// badly.
/// </summary>
/// <remarks>
/// The boot itself is the framework's, in <see cref="Host"/>: this program is the window it leaves
/// behind when a run goes wrong, and the picture that window is drawn in.
/// </remarks>
internal static class Program
{
    /// <summary>Runs the shell, and reports a run that did not end cleanly.</summary>
    /// <param name="args">What was handed to this program, passed on unchanged.</param>
    /// <returns>The shell's own exit code.</returns>
    [STAThread]
    public static int Main(string[] args) => Host.Run(args, CrashWindow.Present);
}
