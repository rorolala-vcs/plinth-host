using Plinth.Contract;

namespace Plinth.ExampleTodo.Plugin;

/// <summary>
/// An example plugin: two docks over one list of todos.
/// </summary>
/// <remarks>
/// The plugin is small on purpose, and every part of what a plugin does is in it: it says what it is
/// in a manifest, registers its own translations, and registers two docks. Nothing else.
/// <para>
/// The two docks share the list through <see cref="TodoStore"/>, which the plugin makes once and hands
/// to each view. A dock view is made by the host when it is opened, so a store kept by the view would
/// be a second list; a store kept by the plugin is the one list both docks read.
/// </para>
/// </remarks>
public sealed class ExampleTodoPlugin : IPlinthPlugin
{
    /// <summary>This plugin's identity, which another plugin would name in its dependencies.</summary>
    public const string Identity = "plinth.example.todo";

    /// <summary>The stable name of the list dock.</summary>
    /// <remarks>Written into the dock layout, so it must not change once shipped.</remarks>
    public const string ListDockNameId = "plinth.example.todo.list";

    /// <summary>The stable name of the details dock.</summary>
    /// <remarks>Written into the dock layout, so it must not change once shipped.</remarks>
    public const string DetailsDockNameId = "plinth.example.todo.details";

    /// <summary>What the two docks read and write.</summary>
    private readonly TodoStore _store = new();

    /// <inheritdoc />
    public PluginManifest Manifest { get; } =
        new(
            new PluginId(Identity),
            "example_todo.name",
            typeof(IPlinthPlugin).Assembly.GetName().Version ?? new Version(0, 0),
            []
        );

    /// <inheritdoc />
    public void Initialize(IPluginHost host)
    {
        ArgumentNullException.ThrowIfNull(host);

        host.I18n.RegisterDirectory(Translations());

        host.Docks.Register(
            new DockRegistration(
                Manifest.Id,
                ListDockNameId,
                "example_todo.dock.list",
                DockOpenMode.Toggle,
                DockSide.Left,
                () => new ListDock(_store)
            )
        );

        host.Docks.Register(
            new DockRegistration(
                Manifest.Id,
                DetailsDockNameId,
                "example_todo.dock.details",
                DockOpenMode.Toggle,
                DockSide.Right,
                () => new DetailsDock(_store)
            )
        );

        host.Log.Info(Plinth.I18n.PlinthI18N.Get("example_todo.started"));
    }

    /// <summary>
    /// The directory this plugin's translations sit in: beside its own assembly, which is the one
    /// place a plugin can be sure of after the host has loaded it.
    /// </summary>
    private static string Translations() =>
        Path.Combine(
            Path.GetDirectoryName(typeof(ExampleTodoPlugin).Assembly.Location)!,
            "i18n",
            "example_todo"
        );
}
