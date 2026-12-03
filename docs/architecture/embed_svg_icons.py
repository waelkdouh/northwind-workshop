"""Make a Graphviz SVG self-contained by embedding its icon images (ES-38).

Graphviz writes every node icon as an <image xlink:href="/path/to/icon.png"> link
to the PNG inside the Python environment that rendered it. Those links break as
soon as the environment is deleted or the SVG is opened on another machine.
This helper replaces each file link with a base64 data URI.

Used by high-level-design.py, low-level-design.py and low-level-design-exchange.py.
"""

import base64
import re
from pathlib import Path

_LINK = re.compile(r'xlink:href="([^"#][^"]*\.png)"')


def embed_icons(svg_path: Path) -> int:
    """Embed every linked PNG in the SVG; return the number embedded."""
    text = svg_path.read_text(encoding="utf-8")
    cache: dict[str, str] = {}

    def to_data_uri(match: re.Match) -> str:
        link = match.group(1)
        if link not in cache:
            data = Path(link).read_bytes()
            cache[link] = "data:image/png;base64," + base64.b64encode(data).decode("ascii")
        return f'xlink:href="{cache[link]}"'

    new_text, count = _LINK.subn(to_data_uri, text)
    svg_path.write_text(new_text, encoding="utf-8")
    return count
