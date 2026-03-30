#!/usr/bin/env python3
"""
Clean source-fr.html:
- Strip navigation/header/footer
- Remove amendment markers (keep current text, drop footnotes)
- Output source-fr-clean.html
"""

import re

with open('source-fr.html', 'r', encoding='iso-8859-1') as f:
    raw = f.read()

# ── 1. Extract relevant content sections ────────────────────────────────────

toc_start  = raw.find('<h2 id="inhoud"')
text_start = raw.find('<h2 id="text"')
# Stop before the "Travaux parlementaires" box
content_end = raw.find('<div id="list-title-sw_t"')

assert toc_start  > 0, "TOC heading not found"
assert text_start > 0, "Text heading not found"
assert content_end > 0, "End marker not found"

content = raw[toc_start:content_end]

# ── 2. Remove amendment footnote blocks ─────────────────────────────────────
# Pattern: &nbsp;&nbsp;----------<BR> followed by one or more footnote lines
# Each footnote line: &nbsp;&nbsp;(<font color=red>N</font>)&lt;...&gt; <BR>
# Terminated by a blank line (<BR><BR>) or next article

footnote_block_re = re.compile(
    r'&nbsp;&nbsp;----------<BR>'          # separator line
    r'(?:&nbsp;&nbsp;\(<font color=red>\d+</font>\)'  # (N)
    r'.*?<BR>\s*)+',                        # rest of footnote line(s)
    re.DOTALL
)
content = footnote_block_re.sub('', content)

# ── 3. Remove amendment opening markers ─────────────────────────────────────
# Pattern: [<sup><font color=red>...N...</font></sup> TEXT]
# The title attribute may contain '>' so we use non-greedy DOTALL matching.

open_marker_re = re.compile(r'\[<sup><font color=red>.*?</font></sup>\s*', re.DOTALL)
content = open_marker_re.sub('', content)

# ── 4. Remove amendment closing markers ─────────────────────────────────────
# Pattern: ]<sup><font color=red>...N...</font></sup>

close_marker_re = re.compile(r'\]<sup><font color=red>.*?</font></sup>', re.DOTALL)
content = close_marker_re.sub('', content)

# ── 5. Sanity check ──────────────────────────────────────────────────────────
remaining_markers = re.findall(r'\[<sup><font color=red>', content)
remaining_footnotes = re.findall(r'&nbsp;&nbsp;----------', content)
print(f"Remaining opening markers : {len(remaining_markers)}")
print(f"Remaining footnote blocks : {len(remaining_footnotes)}")

# ── 6. Wrap in clean HTML ───────────────────────────────────────────────────
html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Code des sociétés et des associations</title>
  <style>
    body {{ font-family: Georgia, serif; max-width: 900px; margin: 2em auto; padding: 0 1em; line-height: 1.6; }}
    h2.list-title {{ font-size: 1.1em; font-weight: bold; border-bottom: 1px solid #ccc; margin-top: 2em; }}
  </style>
</head>
<body>
{content}
</body>
</html>
"""

with open('source-fr-clean.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Written: source-fr-clean.html")
