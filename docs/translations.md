# Translations

## Current status

The user interface is currently **English only**. The source strings live in the Qt
Designer files `scripts/gui/multibootusb.ui` and `scripts/gui/about.ui` and are mirrored
in the generated `scripts/gui/ui_multibootusb.py` / `scripts/gui/ui_about.py`. There are
no `.ts` / `.qm` translation files in the repository yet, and the application does not
install a `QTranslator`.

The generated UI files already wrap visible strings in
`_translate("MainWindow", ...)` (the standard PyQt5 form), so the text can be extracted
by Qt's translation tools without touching the code.

## Adding a language

A complete translation contribution needs a catalog plus the small amount of code that
loads it. The usual Qt Linguist workflow is:

1. Generate a `.ts` catalog with `pylupdate5` (installed with the `PyQt5` pip package),
   for example into a new `scripts/gui/translations/` folder:
   ```bash
   pylupdate5 scripts/gui/multibootusb.ui scripts/gui/about.ui \
       -ts scripts/gui/translations/multibootusb_<lang>.ts
   ```
2. Translate the entries with Qt Linguist (`linguist`) or a text editor.
3. Compile the catalog to `.qm` with `lrelease` from the Qt tools matching PyQt5's Qt
   version:
   ```bash
   lrelease scripts/gui/translations/multibootusb_<lang>.ts
   ```
4. Load the `.qm` with `QTranslator` and `QCoreApplication.installTranslator()` before the
   main window is built (see `scripts/mbusb_gui.py`), and ship the `.qm` files in the
   package data (`setup.py`) and in `packaging/multibootusb.spec`.
5. Say in the pull request which strings are translated and how you checked the UI; do
   not commit unreviewed machine-translated catalogs.

When adding new UI text, edit the `.ui` file and regenerate the matching `ui_*.py` file
(for example with `pyuic5 scripts/gui/multibootusb.ui -o scripts/gui/ui_multibootusb.py`)
rather than editing only the generated file.
