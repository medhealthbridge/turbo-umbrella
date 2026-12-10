"""More stores with no product-creation API we can use: paste-ready listings.

Each writes content/<store>/<book>/listing.md and cover.jpg (see manual.py).
What these stores require was not checked live; the notes say what to verify.
"""

from .manual import ManualListing


def _tags(book, limit):
    return [t for t in (book.listing.get("tags") or [])][:limit]


class TeachersPayTeachers(ManualListing):
    name = "tpt"
    label = "Teachers Pay Teachers"
    hosts_file = True

    def extra(self, book):
        pages = getattr(book, "pages", 0)
        return [
            "## Grade levels", "PreK, Kindergarten (ages 3-5)", "",
            "## Resource type", "Coloring Pages, Printables, Activities", "",
            "## Subject", "Arts & Music > Art, Fine motor skills, Early learning", "",
            "## Format", f"PDF{f', {pages} pages' if pages else ''}", "",
            "## Tags", ", ".join(_tags(book, 10)), "",
        ]


class CreativeFabrica(ManualListing):
    name = "creativefabrica"
    label = "Creative Fabrica"
    hosts_file = True
    notes = "You need to be approved as a Creative Fabrica designer before you can upload."

    def extra(self, book):
        return ["## Category", "Printables > Coloring Pages (kids)", "",
                "## Tags", ", ".join(_tags(book, 15)), ""]

