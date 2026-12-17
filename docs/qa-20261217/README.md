# Browser checks, 17 December 2026

Both theme packages passed eight unit tests in total. Each package also passed five browser samples in both modes (20 runs). These are synthetic HTML samples in headless Chromium 151 with the base stylesheet from Obsidian 1.15.0. They do not run Obsidian, open a vault or test native mobile behavior. See the [earlier desktop test](../ui-verification-20261124.md) for host screenshots.

The images show the root package at 640 pixels wide in Dark and 390 pixels wide in Light. The test checks the exact black or white background on the sample panel, callout, toggle and primary buttons where present.

| Sample | Dark | Light | Actions and observations |
| --- | --- | --- | --- |
| Reading | [Note](dark-reading.png) | [Note](light-reading.png) | Follow a local anchor and check a task beside a callout. |
| Editor | [Selection](dark-editor.png) | [Selection](light-editor.png) | Append text and select the edited line above code and progress. |
| Navigation | [Files](dark-navigation.png) | [Files](light-navigation.png) | Hover a folder and file. Check the inset edges on active and hovered items. |
| Search | [Results](dark-search.png) | [Results](light-search.png) | Type a query and hover a menu row. Check selected and hovered edges. Results are static. |
| Settings | [Controls](dark-settings.png) | [Controls](light-settings.png) | Switch the toggle on and off, check thumb colors, tab to Apply and check its hover color. Both buttons accept clicks without performing any operation. |

## Repeat locally

Run from the repository root with Python, tinycss2, cssselect2, Playwright and its Chromium browser installed. Supply the path to a local Obsidian archive containing app.css. Only the stylesheet is read into memory.

```sh
python -B -m unittest discover -s tests
python -B tests/render_theme.py "path/to/obsidian.asar"
```

An optional second argument to the browser script saves root package screenshots in the specified directory. The test blocks network requests. It checks theme styling only. Search indexing, file operations, saved preferences and plugin interactions require separate host testing.
