# PlinthFonts

## Introduction

Carries the Noto Sans family the Desktop program and the launcher are drawn in, and hands it over as the `FontFamily` both programs and their plugins draw with.

## Boundary

It owns the embedded font files, the address Avalonia reads them from, and the family name. It does not fetch the files: the tree's checks fetch the pinned Noto Sans set into `THIRD_PARTY/Fonts/NotoSans` before they build, and a person setting up a machine does the same. It does not apply the family: the look of each program decides what every word is set in.
