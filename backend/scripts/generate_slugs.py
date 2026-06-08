import re

def generate_slug(name: str) -> str:

    name = str(name).lower()

    # remove possessive 's
    name = re.sub(r"'s\b", "", name)

    # remove remaining apostrophes
    name = name.replace("'", "")

    # remove numbers completely
    name = re.sub(r"\d+", "", name)

    # replace non-alphabetic chars with hyphen
    name = re.sub(r"[^a-z]+", "-", name)

    # remove multiple hyphens
    name = re.sub(r"-+", "-", name)

    return name.strip("-")