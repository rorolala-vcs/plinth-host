using Avalonia;
using Avalonia.Controls;
using Avalonia.Layout;
using Avalonia.Media;

using Plinth.Contract;
using Plinth.I18n;

namespace Plinth.ExampleTodo.Plugin;

/// <summary>The details dock: the title and the notes of the todo being looked at.</summary>
/// <remarks>
/// The two boxes write on every keystroke, and the rows in the list follow through
/// <see cref="TodoItem"/>'s change notifications. What is typed is written where the person typed it,
/// not to a copy that has to be saved.
/// <para>
/// Its header carries one command, which is the shortest thing a header can do: what the dock is
/// showing is emptied, and what is drawn in the list follows.
/// </para>
/// </remarks>
internal sealed class DetailsDock : IDockView
{
    /// <summary>What the title is written in.</summary>
    private readonly TextBox _title = new();

    /// <summary>What the notes are written in, which takes more than one line.</summary>
    private readonly TextBox _notes = new()
    {
        AcceptsReturn = true,
        TextWrapping = TextWrapping.Wrap,
        VerticalContentAlignment = VerticalAlignment.Top,
    };

    /// <summary>What the two boxes read and write.</summary>
    private readonly TodoStore _store;

    /// <summary>Whether the boxes are being filled rather than typed into.</summary>
    /// <remarks>
    /// Filling a box raises its text-changed event, and a write back at that moment would be the store
    /// saying what it has just been told. This is what tells the two apart.
    /// </remarks>
    private bool _filling;

    /// <summary>Makes the dock.</summary>
    /// <param name="store">The list this dock and the list dock share.</param>
    public DetailsDock(TodoStore store)
    {
        _store = store;

        _title.TextChanged += (_, _) => Write();
        _notes.TextChanged += (_, _) => Write();
        _store.Moved += Fill;

        _title.PlaceholderText = PlinthI18N.Get("example_todo.field.title");
        _notes.PlaceholderText = PlinthI18N.Get("example_todo.field.notes");

        View = Build();
        Header = [new DockHeaderCommand("example_todo.command.clear", Clear)];

        Fill();
    }

    /// <inheritdoc />
    public Control View { get; }

    /// <inheritdoc />
    public IReadOnlyList<DockHeaderItem> Header { get; }

    /// <summary>The two labelled fields, the title over the notes.</summary>
    private Grid Build()
    {
        var title = Field("example_todo.field.title", _title);
        var notes = Field("example_todo.field.notes", _notes);

        var grid = new Grid
        {
            RowDefinitions = new RowDefinitions("Auto,*"),
            RowSpacing = 8,
            Margin = new Thickness(12),
            Children = { title, notes },
        };

        Grid.SetRow(notes, 1);

        return grid;
    }

    /// <summary>One labelled field: the label over the box, which fills the rest of the row.</summary>
    /// <param name="key">The key the label is read under.</param>
    /// <param name="box">What is typed into.</param>
    private static DockPanel Field(string key, TextBox box)
    {
        var label = new TextBlock
        {
            Text = PlinthI18N.Get(key),
            Margin = new Thickness(0, 0, 0, 4),
        };

        DockPanel.SetDock(label, Dock.Top);

        return new DockPanel { Children = { label, box } };
    }

    /// <summary>Fills the boxes from the todo being looked at, or empties them when none is.</summary>
    private void Fill()
    {
        _filling = true;

        try
        {
            var current = _store.Current;

            _title.Text = current?.Title ?? string.Empty;
            _notes.Text = current?.Notes ?? string.Empty;

            _title.IsEnabled = current is not null;
            _notes.IsEnabled = current is not null;
        }
        finally
        {
            _filling = false;
        }
    }

    /// <summary>Writes what is in the boxes into the todo being looked at.</summary>
    private void Write()
    {
        if (!_filling)
        {
            _store.Write(_title.Text ?? string.Empty, _notes.Text ?? string.Empty);
        }
    }

    /// <summary>Empties the todo being looked at, which is what the header's command does.</summary>
    private void Clear()
    {
        _title.Text = string.Empty;
        _notes.Text = string.Empty;
    }
}
