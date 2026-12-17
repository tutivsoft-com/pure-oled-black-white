"""Render isolated theme samples with an installed Obsidian obsidian.asar stylesheet."""
import json
import struct
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def host_css(path):
    # Read just the base stylesheet. No host code or vault is loaded.
    with Path(path).open("rb") as archive:
        _, size, _, length = struct.unpack("<4I", archive.read(16))
        entry = json.loads(archive.read(length))["files"]["app.css"]
        archive.seek(8 + size + int(entry["offset"]))
        return archive.read(entry["size"]).decode()


SAMPLES = {
    "reading": """
        <div class="markdown-rendered"><h2>North ridge</h2>
        Follow the <a href="#lake">lake trail</a> to the overlook.
        <div class="callout" data-callout="note" id="lake">Carry water and a map.</div>
        <input type="checkbox"> Pack lunch</div>""",
    "editor": """
        <h3>Field notes</h3><div contenteditable>Morning hike</div>
        <p><code>route = "north"</code></p><progress value="3" max="5"></progress>""",
    "navigation": """
        <div class="workspace-tab-header is-active">Trail journal</div>
        <div class="nav-folder-title">Field notes</div>
        <div class="nav-file-title is-active">North ridge</div>
        <div class="nav-file-title">South shore</div>""",
    "search": """
        <input type="search" placeholder="Find a note">
        <div class="suggestion-item is-selected"><mark>Lake</mark> trail</div>
        <div class="menu-item selected">Open in new tab</div>
        <div class="menu-item">Copy link</div>""",
    "settings": """
        <div class="vertical-tab-nav-item is-active">Appearance</div>
        <div class="setting-item">Show tabs
        <div class="checkbox-container" onclick="this.classList.toggle('is-enabled')"></div></div>
        <button class="mod-cta">Apply</button> <button class="mod-cta mod-destructive">Remove</button>""",
}


def exercise(page, name):
    find = page.locator
    if name == "reading":
        find("a").click()
        assert page.url.endswith("#lake")
        find("input").check()
        assert find("input").is_checked()
    elif name == "editor":
        find("[contenteditable]").click()
        page.keyboard.press("ControlOrMeta+End")
        page.keyboard.type(" at sunrise")
        page.keyboard.press("ControlOrMeta+a")
        assert page.evaluate("getSelection().toString()") == "Morning hike at sunrise"
    elif name == "navigation":
        find(".nav-folder-title").hover()
        edge(find(".nav-folder-title"))
        find(".nav-file-title").last.hover()
        edge(find(".nav-file-title").last)
    elif name == "search":
        find("input").fill("Lake")
        find(".menu-item").last.hover()
        edge(find(".menu-item").last)
    elif name == "settings":
        toggle = find(".checkbox-container")
        thumb = "() => getComputedStyle(document.querySelector('.checkbox-container'),':after').backgroundColor"
        off = page.evaluate(thumb)
        toggle.click()
        page.wait_for_timeout(250)
        assert off != page.evaluate(thumb)
        toggle.click()
        page.wait_for_timeout(250)
        assert page.evaluate(thumb) == off
        toggle.click()
        apply = find("button").first
        page.keyboard.press("Tab")
        assert apply.evaluate("el => el.matches(':focus-visible')")
        color = "el => getComputedStyle(el).color"
        idle = apply.evaluate(color)
        apply.hover()
        page.wait_for_timeout(250)
        assert idle != apply.evaluate(color)
        apply.click()
        find("button").last.click()
        apply.hover()
    for item in find(".is-active,.is-selected,.selected").all():
        edge(item)


def edge(item):
    assert "inset" in item.evaluate("el => getComputedStyle(el).boxShadow")


def run(browser, base, source, output):
    for mode, surface in [("dark", "rgb(0, 0, 0)"), ("light", "rgb(255, 255, 255)")]:
        page = browser.new_page(viewport={"width": 390 if mode == "light" else 640, "height": 258})
        page.route("**/*", lambda route: route.abort())
        for name, sample in SAMPLES.items():
            page.mouse.move(0, 0)
            page.set_content(f'<!doctype html><body class="theme-{mode}"><main>{sample}</main>')
            page.add_style_tag(content=base)
            page.add_style_tag(path=source / "theme.css")
            page.add_style_tag(content="""
              main {padding:22px; background:var(--background-primary); width:100%; height:100%}
              main > * {margin-bottom:10px}
              .setting-item {justify-content:space-between}
            """)
            exercise(page, name)
            for item in page.locator("main,.callout,button,.checkbox-container").all():
                assert item.evaluate("el => getComputedStyle(el).backgroundColor") == surface
            if output:
                page.screenshot(path=output / f"{mode}-{name}.png")
        page.close()
        print(source.name, mode, len(SAMPLES), "samples passed")


if __name__ == "__main__":
    css = host_css(sys.argv[1])
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        run(chromium, css, ROOT, Path(sys.argv[2]) if len(sys.argv) > 2 else None)
        run(chromium, css, ROOT / "next-release", None)
        chromium.close()
