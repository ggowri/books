from pathlib import Path
import json
import html
import re

BASE = Path(__file__).resolve().parent
IGNORE = {".git", ".github", "99", "SEW", "arsc", "mmmd"}
COLORS = ["#65758d", "#50615a", "#7b6956", "#a56f67", "#3f4e67", "#9a7b67", "#8b7e99", "#5d6d82", "#6d5551", "#5f7171", "#71819a", "#7a5e78"]


def monogram(title):
    words = [word for word in title.replace("'", " ").replace("-", " ").split() if word]
    return "".join(word[0].upper() for word in words[:2])


def category(title):
    lower = title.lower()
    if "apocalypse" in lower:
        return "Apocalypse"
    if "rebirth" in lower:
        return "Rebirth"
    if "revenge" in lower or "rejected" in lower:
        return "Revenge"
    if "romance" in lower or "wife" in lower or "married" in lower:
        return "Romance"
    if "godfather" in lower:
        return "Godfather"
    if "hearing" in lower or "voice" in lower:
        return "Supernatural"
    return "Drama"


def generate():
    folders = sorted(
        (path for path in BASE.iterdir()
         if path.is_dir() and path.name not in IGNORE and (path / "index.html").exists()),
        key=lambda path: path.name.lower(),
    )

    stories = []
    for index, folder in enumerate(folders, 1):
        stories.append({
            "title": folder.name,
            "folder": folder.name,
            "number": f"{index:02d}",
            "monogram": monogram(folder.name),
            "category": category(folder.name),
            "color": COLORS[(index - 1) % len(COLORS)],
        })

    (BASE / "stories.json").write_text(json.dumps(stories, ensure_ascii=False, indent=2), encoding="utf-8")
    update_index(stories)
    return stories


def update_html(stories):
    for story in stories:
        file_path = BASE / story["folder"] / "index.html"
        if file_path.exists():
            content = file_path.read_text(encoding="utf-8")
            replacements = {
                r'(<p class="story-title">).*?(</p>)': story["title"],
                r'(<p class="story-category">).*?(</p>)': story["category"],
                r'(<p class="story-number">).*?(</p>)': story["number"],
            }
            for pattern, value in replacements.items():
                content = re.sub(pattern, lambda match, v=value: match.group(1) + html.escape(v) + match.group(2), content)
            file_path.write_text(content, encoding="utf-8")


def update_index(stories):
    index_file = BASE / "index.html"
    index = index_file.read_text(encoding="utf-8")

    cards = []
    for story in stories:
        title = html.escape(story["title"])
        folder = html.escape(story["folder"], quote=True)
        cards.append(
            f'<a class="book-card" href="{folder}/index.html" style="--cover:{story["color"]}">'
            f'<span class="cover"><span class="cover-number">{story["number"]}</span>'
            f'<span class="cover-monogram">{story["monogram"]}</span></span>'
            f'<span class="book-info"><h2>{title}</h2><span class="meta"><span>{story["category"]}</span>'
            f'<span class="arrow">→</span></span></span></a>'
        )

    cards_html = "\n        ".join(cards)
    empty_html = '<div class="empty" id="empty">No stories match your search.</div>'

    index = re.sub(
        r'<nav class="grid" id="library" aria-label="Book library">.*?<div class="empty" id="empty">.*?</div>\s*</nav>',
        f'<nav class="grid" id="library" aria-label="Book library">\n        {cards_html}\n        {empty_html}\n      </nav>',
        index,
        flags=re.S,
    )
    index = re.sub(
        r'<div class="count"[^>]*>[^<]*</div>',
        f'<div class="count" id="story-count">{len(stories)} stories</div>',
        index,
        count=1,
    )
    index_file.write_text(index, encoding="utf-8")


if __name__ == "__main__":
    stories = generate()
    update_html(stories)
    print(f"Generated {len(stories)} stories")
