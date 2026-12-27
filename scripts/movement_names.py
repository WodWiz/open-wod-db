"""Display names for movements whose id isn't what people call them.

An id is a permanent address: apps and websites link to it, so it never changes.
When the common name differs, put it here. Anything not listed is its id in title case.
"""

DISPLAY_NAMES = {
    "wall-climb": "Wall Walk",
}


def movement_name(slug):
    return DISPLAY_NAMES.get(slug) or " ".join(w.capitalize() for w in slug.split("-"))
