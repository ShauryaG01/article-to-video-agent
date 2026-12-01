"""Step 1: fetch a Sherpa Academy article and parse it into addressable blocks.

Every block gets a stable id (e.g. S2.P1 = section 2, paragraph 1) so that later steps
can cite exactly which part of the article a screenplay line comes from.
No LLM is involved here: extraction is deterministic, so the "source of truth" is fixed.
"""
from __future__ import annotations
import json, re, sys, urllib.request
from dataclasses import dataclass, field, asdict
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; sherpa2video/0.1)"
ALLOWED_HOST = "sherpa.pocketfm.com"


@dataclass
class Block:
    id: str
    kind: str            # paragraph | list_item | example | callout | step
    text: str
    source: str = ""     # for examples: the title/episode the excerpt comes from


@dataclass
class Section:
    id: str
    heading: str
    level: int
    blocks: list[Block] = field(default_factory=list)


@dataclass
class Article:
    url: str
    title: str
    subtitle: str
    module: str
    read_time: str
    level: str
    in_short: list[str]
    sections: list[Section]

    def all_blocks(self):
        for s in self.sections:
            for b in s.blocks:
                yield b

    def full_text(self) -> str:
        parts = [self.title, self.subtitle, *self.in_short]
        for s in self.sections:
            parts.append(s.heading)
            parts += [b.text + (" " + b.source if b.source else "") for b in s.blocks]
        return "\n".join(parts)

    def block_ids(self) -> set[str]:
        return {b.id for b in self.all_blocks()} | {s.id for s in self.sections}

    def to_prompt_text(self) -> str:
        """Compact, id-annotated rendering that is fed to the LLM."""
        out = [f"TITLE: {self.title}", f"SUBTITLE: {self.subtitle}",
               f"MODULE: {self.module} | {self.read_time} | {self.level}", "IN SHORT:"]
        out += [f"  [IS{i+1}] {t}" for i, t in enumerate(self.in_short)]
        for s in self.sections:
            out.append(f"\n## [{s.id}] {s.heading}")
            for b in s.blocks:
                tag = b.kind.upper() + (f" from {b.source}" if b.source else "")
                out.append(f"[{b.id}] ({tag}) {b.text}")
        return "\n".join(out)


def fetch(url: str) -> str:
    if ALLOWED_HOST not in url:
        raise ValueError(f"Only {ALLOWED_HOST} articles are supported: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def _clean(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def parse(html: str, url: str) -> Article:
    soup = BeautifulSoup(html, "html.parser")
    art = soup.find("article")
    if art is None:
        raise ValueError("No <article> element found; page layout may have changed")
    h1 = art.find("h1")
    title = _clean(h1.get_text()) if h1 else ""
    sub_el = h1.find_next("p") if h1 else None
    subtitle = _clean(sub_el.get_text()) if sub_el else ""
    meta_el = sub_el.find_next("p") if sub_el else None
    meta = _clean(meta_el.get_text()) if meta_el else ""
    module = read_time = level = ""
    m = re.match(r"(.*?)\s*·\s*(\d+\s*min read)\s*(.*)", meta)
    if m:
        module, read_time, level = m.group(1), m.group(2), m.group(3)

    body = art.find(class_=re.compile(r"academy-lesson-module.*__body"))
    if body is None:
        raise ValueError("Article body container not found")

    in_short: list[str] = []
    sections: list[Section] = []
    cur: Section | None = None
    counters: dict[str, int] = {}

    def nxt(prefix: str) -> str:
        counters[prefix] = counters.get(prefix, 0) + 1
        return f"{prefix}{counters[prefix]}"

    seen = set()
    for el in body.find_all(["h2", "h3", "p", "li", "blockquote", "figcaption", "table", "img"]):
        if id(el) in seen:
            continue
        if el.name != "table" and el.find_parent("table"):
            continue  # cells are handled with their table
        if el.name == "img":
            alt = _clean(el.get("alt") or "")
            if alt and cur is not None and len(alt) > 15:
                cur.blocks.append(Block(f"{cur.id}.F{len(cur.blocks)+1}", "figure", alt))
            continue
        if el.name == "table":
            if cur is None:
                cur = Section(id="S0", heading="(intro)", level=2)
                sections.append(cur)
            rows = [[_clean(c.get_text(" ")) for c in r.find_all(["th", "td"])] for r in el.find_all("tr")]
            if rows:
                head = rows[0]
                for r in rows[1:]:
                    cells = "; ".join(f"{h}: {v}" for h, v in zip(head, r))
                    cur.blocks.append(Block(f"{cur.id}.T{len(cur.blocks)+1}", "table_row", cells))
            continue
        txt = _clean(el.get_text(" "))
        if not txt:
            continue
        # skip nested duplicates: children of a blockquote are handled with it
        if el.name in ("p", "li") and el.find_parent("blockquote"):
            continue
        if el.name == "figcaption":
            continue
        if txt.lower().startswith("was this article helpful"):
            break  # everything after this is related-article navigation, not the article
        if re.match(r"^(Step|Screen) \d+ of \d+", txt) and len(txt) < 40:
            continue  # screenshot-carousel labels, no information
        if el.name == "h2" and txt.lower() == "in short":
            # the "In short" box: list items that follow until the first prose h2
            box = el.find_parent(class_=re.compile("prose-box"))
            if box:
                for li in box.find_all("li"):
                    in_short.append(_clean(li.get_text(" ")))
                    seen.add(id(li))
                for p in box.find_all("p"):
                    seen.add(id(p))
            continue
        if el.name in ("h2", "h3"):
            cur = Section(id=f"S{len(sections)+1}", heading=txt, level=int(el.name[1]))
            sections.append(cur)
            counters = {}
            continue
        if cur is None:
            cur = Section(id="S0", heading="(intro)", level=2)
            sections.append(cur)
        if el.name == "blockquote":
            cap = el.find_next("figcaption")
            src = _clean(cap.get_text(" ")) if cap else ""
            lines = [_clean(p.get_text(" ")) for p in el.find_all("p")] or [txt]
            cur.blocks.append(Block(f"{cur.id}.X{len(cur.blocks)+1}", "example", " ".join(lines), src))
        elif el.name == "li":
            if any(id(el) == i for i in seen):
                continue
            cur.blocks.append(Block(f"{cur.id}.L{len(cur.blocks)+1}", "list_item", txt))
        else:
            if any(c in (el.get("class") or [""])[0] for c in ("type-body-sm",)):
                continue
            cur.blocks.append(Block(f"{cur.id}.P{len(cur.blocks)+1}", "paragraph", txt))
    # drop empty sections and renumber so ids are dense and stable
    sections = [s for s in sections if s.blocks]
    for i, s in enumerate(sections, 1):
        old = s.id
        s.id = f"S{i}"
        for j, b in enumerate(s.blocks, 1):
            b.id = f"{s.id}.{b.kind[0].upper() if b.kind != 'list_item' else 'L'}{j}"
    return Article(url, title, subtitle, module, read_time, level, in_short, sections)


def load(url_or_path: str) -> Article:
    if url_or_path.startswith("http"):
        return parse(fetch(url_or_path), url_or_path)
    html = open(url_or_path, encoding="utf-8").read()
    return parse(html, url_or_path)


if __name__ == "__main__":
    a = load(sys.argv[1])
    print(a.to_prompt_text() if "--text" in sys.argv else json.dumps(asdict(a), indent=2, ensure_ascii=False))
