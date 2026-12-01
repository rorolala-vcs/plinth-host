using System.ComponentModel;
using System.Runtime.CompilerServices;

using Plinth.I18n;

namespace Plinth.ExampleTodo.Plugin;

/// <summary>One todo: a title and the notes under it.</summary>
/// <remarks>
/// The two properties raise <see cref="PropertyChanged"/>, which is what the list dock's rows bind to:
/// a title typed into the details dock is the one the row already on the screen shows, without the
/// list being built again.
/// </remarks>
internal sealed class TodoItem : INotifyPropertyChanged
{
    /// <summary>The title, as the row in the list shows it.</summary>
    private string _title;

    /// <summary>The notes under the title.</summary>
    private string _notes;

    /// <summary>Makes one todo.</summary>
    /// <param name="title">What it is called.</param>
    /// <param name="notes">What is written under the title.</param>
    public TodoItem(string title, string notes)
    {
        _title = title;
        _notes = notes;
    }

    /// <inheritdoc />
    public event PropertyChangedEventHandler? PropertyChanged;

    /// <summary>What the todo is called.</summary>
    public string Title
    {
        get => _title;
        set => Set(ref _title, value);
    }

    /// <summary>What is written under the title.</summary>
    public string Notes
    {
        get => _notes;
        set => Set(ref _notes, value);
    }

    /// <summary>Keeps `value` and says the property it belongs to has changed.</summary>
    /// <param name="field">The field behind the property.</param>
    /// <param name="value">What it is being set to.</param>
    /// <param name="name">The property's name, filled in by the compiler.</param>
    private void Set(ref string field, string value, [CallerMemberName] string? name = null)
    {
        if (field == value)
        {
            return;
        }

        field = value;
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));
    }
}

/// <summary>The list both docks read, and which todo they are looking at.</summary>
/// <remarks>
/// One instance per plugin rather than per dock: a dock view is made by the host when the dock is
/// opened, so a list kept by the view would be a second list, and the two docks would disagree about
/// what a todo is.
/// </remarks>
internal sealed class TodoStore
{
    /// <summary>The todos, in the order they were added.</summary>
    private readonly List<TodoItem> _items = [];

    /// <summary>Which todo is being looked at, or minus one when none is.</summary>
    private int _index = -1;

    /// <summary>Raised when a todo is added or removed, which is when the rows change.</summary>
    public event Action? Changed;

    /// <summary>Raised when another todo is being looked at.</summary>
    public event Action? Moved;

    /// <summary>The todos.</summary>
    public IReadOnlyList<TodoItem> Items => _items;

    /// <summary>Which todo is being looked at, as the list dock's selection reads it.</summary>
    public int Index => _index;

    /// <summary>The todo being looked at, or nothing when none is.</summary>
    public TodoItem? Current =>
        _index >= 0 && _index < _items.Count ? _items[_index] : null;

    /// <summary>Adds one todo at the end, and looks at it.</summary>
    public void Add()
    {
        _items.Add(new TodoItem(PlinthI18N.Get("example_todo.item.untitled"), string.Empty));
        _index = _items.Count - 1;

        Changed?.Invoke();
        Moved?.Invoke();
    }

    /// <summary>Removes the todo being looked at, and looks at the one that takes its place.</summary>
    public void Remove()
    {
        if (Current is null)
        {
            return;
        }

        _items.RemoveAt(_index);
        _index = _items.Count == 0 ? -1 : Math.Min(_index, _items.Count - 1);

        Changed?.Invoke();
        Moved?.Invoke();
    }

    /// <summary>Looks at the todo at `index`, or at none when it names no todo.</summary>
    /// <param name="index">Which todo.</param>
    public void Look(int index)
    {
        var next = index >= 0 && index < _items.Count ? index : -1;

        if (next == _index)
        {
            return;
        }

        _index = next;
        Moved?.Invoke();
    }

    /// <summary>Writes into the todo being looked at.</summary>
    /// <param name="title">What it is called.</param>
    /// <param name="notes">What is written under the title.</param>
    public void Write(string title, string notes)
    {
        if (Current is not { } item)
        {
            return;
        }

        item.Title = title;
        item.Notes = notes;
    }
}
