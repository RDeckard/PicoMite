# FM Manual Regression Checklist

Use this sheet during manual validation. Mark each item Pass/Fail and add notes.

## Test Metadata

- Build/commit:
- Date:
- Hardware/console mode:
- Drives tested:
- Tester:

## 1) Launch And UI

- [ ] FM launches with two panels and status line.
- [ ] Active panel highlight is correct.
- [ ] Marker column is visible and updates.

## 2) Navigation

- [ ] Up/Down, PgUp/PgDn, Home/End work.
- [ ] Tab toggles panels. Left and Right select their respective panels.
- [ ] Backspace goes to parent directory.
- [ ] Enter on directory opens directory.

## 3) Open Behavior

- [ ] Enter on BAS launches program.
- [ ] Enter on audio starts playback.
- [ ] Enter on BMP/JPG/PNG shows preview.

## 4) Sorting

- [ ] S cycles Name -> Datetime -> Type then name.
- [ ] Name sort order is correct.
- [ ] Datetime sort is newest first.
- [ ] Type then name groups by type, then name.

## 5) Sort Persistence

- [ ] Set different sort mode per panel.
- [ ] Exit FM and relaunch.
- [ ] Paths, filters, active panel, and per-panel sort restore.

## 6) Type-Select

- [ ] Press / enters type-select mode.
- [ ] Entering type-select forces Name sort.
- [ ] Fast typing does not drop characters.
- [ ] Match updates after brief debounce.
- [ ] Backspace edits prefix.
- [ ] Enter opens the selection. Esc cancels.

## 7) Filtering

- [ ] F9 or F sets the filter and updates the list.
- [ ] F10 or W clears the filter and restores the full list.

## 8) Multi-Select Marks

- [ ] Space toggles current mark.
- [ ] `*` marks all items.
- [ ] `\` clears all marks.
- [ ] Marks render correctly after scroll/redraw.

## 9) Copy/Delete Behavior

- [ ] With marks: F5 copies all marked items.
- [ ] With marks: DEL deletes all marked items (single confirm).
- [ ] With marks: X recursively deletes marked items (double confirm).
- [ ] Without marks: operations apply to selected item only.

## 10) Move Semantics

- [ ] Same-drive file move with M succeeds.
- [ ] Same-drive directory move with M succeeds.
- [ ] Cross-drive file move with M succeeds (copy + delete).
- [ ] Cross-drive directory move with M is rejected.
- [ ] Cross-drive directory transfer works via copy then delete.

## 11) Other File Operations

- [ ] R renames the selected item.
- [ ] F11 or K creates a directory in the active panel.
- [ ] D duplicates selected file/directory.
- [ ] N creates empty file and opens editor.
- [ ] G jumps to valid absolute/relative paths.

## 12) Safety And Edge Cases

- [ ] Dot entries are protected from destructive operations.
- [ ] Destination-inside-source protection works.
- [ ] N on an existing file preserves its contents.
- [ ] Copy prompts before overwriting. N skips the file and Esc stops further copies.
- [ ] Selecting B without a card reports the problem. Verify the panel header before writing.
- [ ] Error messages are clear and non-destructive.

## 13) Cache/Refresh Integrity

- [ ] After copy/move/delete/rename, lists refresh correctly.
- [ ] Selection remains in valid range.
- [ ] Marks do not drift to wrong entries after sort/filter/path changes.

## 14) Editor Integration

- [ ] F3 or L lists the selected file. F4 or E opens it in the editor.
- [ ] F1 saves changes and returns to FM. Esc, Y and Enter discard changes.
- [ ] F2 in the editor saves and runs a BASIC file.
- [ ] BASIC error round-trip returns to expected editor location.

## Results Summary

- Total cases:
- Passed:
- Failed:
- Known limitations confirmed:
- Follow-up issues:
