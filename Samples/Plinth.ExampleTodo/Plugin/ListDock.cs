using Avalonia.Controls;
using Avalonia.Controls.Templates;
using Avalonia.Data;

using Plinth.Contract;
using Plinth.I18n;

namespace Plinth.ExampleTodo.Plugin;

/// <summary>The list dock: every todo, and the two commands that change the list.</summary>
/// <remarks>
/// The rows are made once and then follow the todo they show, so writing a title in the details dock
/// is the title the row already on the screen reads: the list is not built again for a keystroke.
/// <para>
/// The two commands stand in the dock's own header, which is where a person reaches for what the dock
/// is showing rather than for what it shows. The words are keys rather than text: the host renders
/// them, so a label this plugin never translated is a key on the screen rather than nothing.
/// </para>
/// </remarks>
internal sealed class ListDock : IDockView
{
    /// <summary>The rows and the selection the list is drawn from.</summary>
    private readonly ListBox _list = new();

    /// <summary>What the rows read and the commands write.</summary>
    private readonly TodoStore _store;

    /// <summary>
    /// Whether the list is being filled rather than read by a person.
    /// </summary>
    /// <remarks>
    /// Filling the list clears its selection first, and a cleared selection would be a message to the
    /// store that nothing is being looked at. This is what tells the two apart.
    /// </remarks>
    private bool _filling;

    /// <summary>Makes the dock.</summary>
    /// <param name="store">The list this dock and the details dock share.</param>
    public ListDock(TodoStore store)
    {
        _store = store;

        _list.ItemTemplate = new FuncDataTemplate<TodoItem>((_, _) => Row());
        _list.SelectionChanged += (_, _) =>
        {
            if (!_filling)
            {
                _store.Look(_list.SelectedIndex);
            }
        };

        _store.Changed += Fill;
        _store.Moved += Follow;

        View = new DockPanel { Children = { _list } };
        Header =
        [
            new DockHeaderCommand("example_todo.command.add", _store.Add),
            new DockHeaderCommand("example_todo.command.remove", _store.Remove),
        ];
    }

    /// <inheritdoc />
    public Control View { get; }

    /// <inheritdoc />
    public IReadOnlyList<DockHeaderItem> Header { get; }

    /// <summary>One row: a todo's title, which follows the todo it shows.</summary>
    private static TextBlock Row()
    {
        var row = new TextBlock();
        row[!TextBlock.TextProperty] = new Binding(nameof(TodoItem.Title));

        return row;
    }

    /// <summary>Draws the todos that are there now, and selects the one being looked at.</summary>
    private void Fill()
    {
        _filling = true;

        try
        {
            _list.ItemsSource = _store.Items.ToArray();
            _list.SelectedIndex = _store.Index;
        }
        finally
        {
            _filling = false;
        }
    }

    /// <summary>Moves the list's selection to whatever the store has moved to.</summary>
    private void Follow()
    {
        _filling = true;

        try
        {
            _list.SelectedIndex = _store.Index;
        }
        finally
        {
            _filling = false;
        }
    }
}
