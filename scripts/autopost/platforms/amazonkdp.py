"""Amazon KDP: a printed paperback, uploaded by hand (KDP has no public API).

The pack holds the listing (title, subtitle, author, description, 7 keywords,
categories, reading age) and the print numbers worked out from the real page
count: interior page count, spine width and the full cover size. The figures
use KDP's published paper thicknesses; confirm them with KDP's own cover
calculator before ordering a proof. The interior PDF itself still has to be
made print-ready (trim size, margins) — that can't be done from here.
"""

from .etsy import plain_text
from .manual import ManualListing

# Inches of spine per interior page, by paper (KDP's published figures).
PAPER = {"white": 0.002252, "cream": 0.0025, "color": 0.002347}
BLEED = 0.125
MIN_PAGES = 24
SPINE_TEXT_FROM = 80  # KDP only allows spine text on thicker books


def print_numbers(pdf_pages, trim=(8.5, 11.0), paper="white", single_sided=True):
    """Interior page count, spine width and full cover size, in inches."""
    pages = max(int(pdf_pages or 0), 0) * (2 if single_sided else 1)
    pages += pages % 2  # KDP counts even pages
    pages = max(pages, MIN_PAGES)
    spine = round(pages * PAPER[paper], 4)
    width = round(BLEED * 2 + trim[0] * 2 + spine, 3)
    height = round(BLEED * 2 + trim[1], 3)
    return {"pages": pages, "spine": spine, "width": width, "height": height,
            "spine_text": pages >= SPINE_TEXT_FROM,
            "px": (round(width * 300), round(height * 300))}


class AmazonKDP(ManualListing):
    name = "amazonkdp"
    label = "Amazon KDP"
    hosts_file = True
    notes = ("Paperback: Amazon prints and ships each copy. KDP asks whether content is AI-generated "
             "and does not allow other people's characters — answer honestly.")

    def extra(self, book):
        conf = self.conf
        trim = tuple(conf.get("trim", [8.5, 11.0]))
        paper = conf.get("paper", "white")
        single = bool(conf.get("single_sided", True))
        n = print_numbers(getattr(book, "pages", 0), trim, paper, single)
        tags = [t for t in (book.listing.get("tags") or []) if len(t) <= 50][:7]
        author = conf.get("author") or self.cfg.get("marketing.shop_name", "") or "(your pen name)"
        return [
            "## Subtitle", conf.get("subtitle", "A Coloring Book for Kids Ages 3-5"), "",
            "## Author", str(author), "",
            "## Keywords (up to 7)", *[f"- {t}" for t in tags], "",
            "## Categories (suggested)",
            "- Juvenile Nonfiction > Activity Books > Coloring",
            "- Juvenile Nonfiction > Concepts > General", "",
            "## Reading age", "3 to 5 years", "",
            "## Print settings",
            f"- Trim size: {trim[0]} x {trim[1]} in · paper: {paper} · ink: black & white",
            f"- Interior: {n['pages']} pages{' (every coloring page followed by a blank back)' if single else ''}",
            f"- Spine width: {n['spine']} in{'' if n['spine_text'] else ' — too thin for spine text'}",
            f"- Full cover (with {BLEED} in bleed): {n['width']} x {n['height']} in"
            f" = {n['px'][0]} x {n['px'][1]} px at 300 dpi",
            "- Confirm these in KDP's cover calculator, then order a proof copy.", "",
            "## Price", "Set it in KDP: the minimum depends on the printing cost it shows you.", "",
        ]

    def price_lines(self, book):
        return []  # priced in KDP itself, after it shows the printing cost
