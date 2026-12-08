"""Apply the profile's Catppuccin accents to the generated trophy SVG."""

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
NS = {"svg": SVG}
PALETTES = {
    "Commits": ("#a6e3a1", "#182820"),
    "Followers": ("#89b4fa", "#1b263a"),
    "Experience": ("#f9e2af", "#30281f"),
    "PullRequest": ("#f38ba8", "#30212d"),
    "Issues": ("#94e2d5", "#172a2b"),
    "Reviews": ("#cba6f7", "#292038"),
}

path = Path(sys.argv[1])
ET.register_namespace("", SVG)
tree = ET.parse(path)
cards = tree.getroot().findall("svg:svg", NS)
if not cards:
    raise ValueError("The trophy generator returned no cards")

for index, card in enumerate(cards):
    title = card.findtext("svg:text", namespaces=NS)
    background_rect = card.find("svg:rect", NS)
    if not title or background_rect is None:
        raise ValueError("The generated trophy card is missing its title or background")
    accent, background = PALETTES.get(title.strip(), ("#bac2de", "#1e1e2e"))
    replacements = {
        "#282828": background,
        "#301503": background,
        "#151e1a": background,
        "#e1e4e8": accent,
        "#ebdbb2": "#cdd6f4",
        "#98971a": accent,
        "#689d6a": accent,
        "#fabd26": accent,
        "#83a598": accent,
        "#d65d0e": accent,
        "#928374": accent,
    }
    background_rect.set("fill", background)
    gradients = {}
    for gradient in card.findall(".//svg:linearGradient", NS):
        original = gradient.get("id")
        if original:
            gradients[f"url(#{original})"] = f"url(#card-{index}-{original})"
            gradient.set("id", f"card-{index}-{original}")

    for element in card.iter():
        for attribute in ("fill", "stroke", "stop-color"):
            color = element.get(attribute)
            if color:
                element.set(attribute, replacements.get(color.lower(), gradients.get(color, color)))

tree.write(path, encoding="utf-8", xml_declaration=True)
