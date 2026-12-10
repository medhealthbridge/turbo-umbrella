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


class Shopee(ManualListing):
    name = "shopee"
    label = "Shopee"
    currency = "PHP"
    hosts_file = True
    notes = ("Check first: Shopee PH may prohibit digital products that are instantly accessible. "
             "Ask Shopee seller support in writing before listing a PDF, or sell a printed copy instead.")


class Lazada(ManualListing):
    name = "lazada"
    label = "Lazada"
    currency = "PHP"
    hosts_file = True
    notes = ("Check first: Lazada's Digital Goods category reportedly needs a business (corporate) seller "
             "account and whitelisting. Ask Lazada seller support before listing a PDF.")
