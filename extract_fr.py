#!/usr/bin/env python3
"""
Parse source-fr-clean.html → csa-fr.json

Hierarchy: partie > livre > titre > chapitre > section > sous_section > article
Articles may appear at any level.
"""

import re
import json
import html
from html.parser import HTMLParser

# ── helpers ──────────────────────────────────────────────────────────────────

class TextExtractor(HTMLParser):
    """Strip HTML tags; convert <BR> → \n, &nbsp; → space."""
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'br':
            self.parts.append('\n')

    def handle_data(self, data):
        self.parts.append(data)

    def handle_entityref(self, name):
        if name == 'nbsp':
            self.parts.append(' ')
        else:
            self.parts.append(html.unescape(f'&{name};'))

    def handle_charref(self, name):
        self.parts.append(html.unescape(f'&#{name};'))

    def get_text(self):
        return ''.join(self.parts)


def strip_html(fragment: str) -> str:
    extractor = TextExtractor()
    extractor.feed(fragment)
    text = extractor.get_text()
    # Normalise whitespace: collapse spaces/tabs but keep meaningful newlines
    lines = [re.sub(r'[ \t]+', ' ', ln).strip() for ln in text.split('\n')]
    # Drop leading/trailing blank lines; collapse 3+ blank lines to 1
    cleaned = []
    blank_run = 0
    for ln in lines:
        if ln == '':
            blank_run += 1
            if blank_run <= 1:
                cleaned.append('')
        else:
            blank_run = 0
            cleaned.append(ln)
    return '\n'.join(cleaned).strip()


# ── tokeniser ────────────────────────────────────────────────────────────────

# Matches any named anchor in the text body
ANCHOR_RE = re.compile(r"<A\s+NAME='([^']+)'[^>]*>", re.IGNORECASE)

# Heading patterns: tag → (level, keyword_pattern)
HEADING_LEVELS = [
    ('partie',       1, re.compile(r'^PARTIE\b',       re.IGNORECASE)),
    ('livre',        2, re.compile(r'^LIVRE\b',        re.IGNORECASE)),
    ('titre',        3, re.compile(r'^TITRE\b',        re.IGNORECASE)),
    ('chapitre',     4, re.compile(r'^CHAPITRE\b',     re.IGNORECASE)),
    ('section',      5, re.compile(r'^Section\b',      re.IGNORECASE)),
    ('sous_section', 6, re.compile(r'^Sous-section\b', re.IGNORECASE)),
]

ARTICLE_ANCHOR_RE = re.compile(r'^Art\.\d+:', re.IGNORECASE)

# Extract the number+title text immediately following a heading anchor
HEADING_TEXT_RE = re.compile(
    r"<A\s+NAME='LNK[^']*'[^>]*>"   # opening anchor
    r"([^<]+)"                        # tag text (e.g. "PARTIE 1re.")
    r"</A>\s*"                        # close anchor
    r"([^<]*)"                        # title text following the anchor
    , re.IGNORECASE
)

# Article anchor + number reconstruction
ART_ANCHOR_RE = re.compile(
    r"<A\s+NAME='(Art\.[^']+)'[^>]*>"   # anchor with id
    r".*?"                                # "Art." or "Article"
    r"</A>\s*"
    r"<A[^>]*>\s*([^<]+)\s*</A>"         # article number link
    r"\."                                 # dot after number
    , re.IGNORECASE | re.DOTALL
)


def tokenise(text_section: str) -> list[dict]:
    """Split the text section into heading/article tokens."""
    tokens = []

    # Split on every named anchor
    splits = ANCHOR_RE.split(text_section)
    # splits = [pre_text, anchor_name, chunk, anchor_name, chunk, ...]
    # We iterate pairwise: (anchor_name, chunk_following_it)
    it = iter(splits)
    _pre = next(it)  # discard text before first anchor

    for anchor_name in it:
        chunk = next(it)

        if ARTICLE_ANCHOR_RE.match(anchor_name):
            # ── article token ─────────────────────────────────────────────
            # Reconstruct full fragment to pull the article id cleanly
            fragment = f"<A NAME='{anchor_name}'>" + chunk

            # Extract article number from the second <A> tag
            m = ART_ANCHOR_RE.match(fragment)
            if m:
                art_id   = m.group(1).replace('Art.', '')   # e.g. "1:1"
                art_num  = m.group(2).strip()               # e.g. " 1:1"
                body_start = m.end()
                body_html = fragment[body_start:]
            else:
                # Fallback: use anchor name
                art_id   = anchor_name.replace('Art.', '')
                art_num  = art_id
                body_html = chunk

            text = strip_html(body_html)
            tokens.append({'type': 'article', 'id': art_id.strip(), 'text': text})

        elif anchor_name.startswith('LNK'):
            # ── heading token ─────────────────────────────────────────────
            fragment = f"<A NAME='{anchor_name}'>" + chunk
            m = HEADING_TEXT_RE.match(fragment)
            if not m:
                continue

            tag_text   = m.group(1).strip()   # e.g. "PARTIE 1re."
            title_text = m.group(2).strip()   # e.g. "Dispositions générales."

            # Determine heading level
            level_name = None
            level_num  = None
            for name, lvl, pat in HEADING_LEVELS:
                if pat.match(tag_text):
                    level_name = name
                    level_num  = lvl
                    break
            if level_name is None:
                continue  # unknown heading type, skip

            # Extract the ordinal number from tag_text
            # e.g. "PARTIE 1re." → "1re", "LIVRE 1er." → "1er", "TITRE 2." → "2"
            number_m = re.search(r'[\d/]+\w*', tag_text)
            number = number_m.group(0) if number_m else ''

            # Clean title (remove trailing period)
            title = re.sub(r'\.\s*$', '', title_text).strip()

            tokens.append({
                'type':   level_name,
                'level':  level_num,
                'id':     anchor_name,
                'number': number,
                'title':  title,
            })

    return tokens


# ── tree builder ─────────────────────────────────────────────────────────────

def build_tree(tokens: list[dict]) -> list[dict]:
    """
    Build a nested tree from flat tokens.
    Each heading node gains a 'children' list.
    Articles are leaf nodes.
    """
    # Stack of (level_num, node)
    stack: list[tuple[int, dict]] = []
    roots: list[dict] = []

    def current_children():
        return stack[-1][1]['children'] if stack else roots

    for tok in tokens:
        if tok['type'] == 'article':
            node = {'id': tok['id'], 'text': tok['text']}
            current_children().append({'type': 'article', **node})
        else:
            level = tok['level']
            node = {
                'type':     tok['type'],
                'id':       tok['id'],
                'number':   tok['number'],
                'title':    tok['title'],
                'children': [],
            }
            # Pop stack until we're at a shallower level
            while stack and stack[-1][0] >= level:
                stack.pop()

            current_children().append(node)
            stack.append((level, node))

    return roots


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    with open('source-fr-clean.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract only the Texte section
    text_start = content.find('<h2 id="text"')
    assert text_start >= 0, "<h2 id='text'> not found"
    text_section = content[text_start:]

    tokens = tokenise(text_section)

    total_articles  = sum(1 for t in tokens if t['type'] == 'article')
    total_headings  = sum(1 for t in tokens if t['type'] != 'article')
    print(f"Tokens: {len(tokens)}  ({total_headings} headings, {total_articles} articles)")

    tree = build_tree(tokens)

    output = {
        'title': 'Code des sociétés et des associations',
        'language': 'fr',
        'source': '2019A40586_F',
        'children': tree,
    }

    with open('csa-fr.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Written: csa-fr.json  ({len(tree)} top-level parts)")


if __name__ == '__main__':
    main()
