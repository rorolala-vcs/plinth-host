using System.Runtime.CompilerServices;

using Plinth.Configuration;

namespace PlinthHost.IntegrationTests;

/// <summary>
/// Points the host's configuration at a scratch root for the whole run.
/// </summary>
/// <remarks>
/// The host writes its files under the platform's data directory. A test run must not touch the
/// person's own, so the root is named here before anything reads it. The module initializer runs when
/// this assembly is loaded, which is before any test body, and the root is removed when the run ends.
/// </remarks>
internal static class DataHome
{
    /// <summary>The scratch root every configuration file is written under for this run.</summary>
    public static string Root { get; } = Path.Combine(
        Path.GetTempPath(),
        $"plinth-host-{Guid.NewGuid():N}"
    );

    /// <summary>Names the root before anything asks where it is.</summary>
    [ModuleInitializer]
    internal static void SetUp()
    {
        Directory.CreateDirectory(Root);

        // The framework's own default is the person's data directory; this suite is nobody's, so it
        // names a root of its own instead.
        ConfigPaths.Root = Root;

        AppDomain.CurrentDomain.ProcessExit += (_, _) => Remove();
    }

    /// <summary>
    /// Forgets every configuration file, so a test begins with none.
    /// </summary>
    public static void Clean()
    {
        if (Directory.Exists(Root))
        {
            Directory.Delete(Root, recursive: true);
        }

        Directory.CreateDirectory(Root);
    }

    /// <summary>Removes the scratch root, tolerating a file the run still holds.</summary>
    private static void Remove()
    {
        try
        {
            Directory.Delete(Root, recursive: true);
        }
        catch (IOException)
        {
            // A file still held when the run ends is nothing to fail a test run over.
        }
    }
}
