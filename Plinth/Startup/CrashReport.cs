namespace Plinth;

/// <summary>
/// What a run that did not end cleanly is told about itself, and where the same words were written.
/// </summary>
/// <remarks>
/// The framework decides that a run ended badly and what the report says; what becomes of the report,
/// a window, a dialog or a terminal, is the program's answer. That is the one part of the boot a
/// framework cannot make for every program: a window is drawn in a face and a style the program
/// chooses.
/// </remarks>
/// <param name="Code">What the run ended with.</param>
/// <param name="Text">The report, as it is shown.</param>
/// <param name="LogPath">
/// Where the report was written beside the other crash reports, or nothing when it could not be.
/// </param>
public sealed record CrashReport(int Code, string Text, string? LogPath);
