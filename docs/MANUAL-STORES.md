# Stores without a product API we can use

None of these lets a program create a product for you (or, for Shopee and
Lazada, only through an approved partner app — not worth it for one shop). So
for each new book the publisher writes a ready-to-paste listing:

```
content/<store>/<book>/listing.md + cover.jpg
```

Switch each one on or off in the panel (Schedule → Where it posts) or in
`config.yml`. Your part, per book and store: open the folder, add the product,
paste the fields, upload `cover.jpg` and the PDF (or the Drive link where the
store wants a link). Claude in Chrome can do the pasting from these files.

| Store | Default | Notes |
|---|---|---|
| Raket.ph | on | Paste the Drive link; set it to "Anyone with the link can view". Price in PHP. |
| Payhip | on | Upload the PDF. |
| Lemon Squeezy | on | Upload the PDF. |
| Amazon KDP | on | A **printed paperback**, not a PDF download. The pack has title, subtitle, author, 7 keywords, categories, reading age, and the print numbers from your real page count: interior pages (blank back behind each coloring page by default), spine width and the full cover size at 300 dpi. Your Canva interior must be made print-ready at the trim size (8.5 × 11 in by default). Confirm the numbers in KDP's cover calculator and order a proof. KDP asks about AI-generated content — answer honestly. |
| Teachers Pay Teachers | on | Grade levels PreK–K, resource type and tags filled in. |
| Creative Fabrica | off | Switch on once you're approved as a designer. |
| Shopee | off | Shopee PH may prohibit instantly accessible digital products. Ask seller support in writing first, or sell a printed copy. |
| Lazada | off | Digital goods reportedly need a business (corporate) seller account and whitelisting. Ask seller support first. |

Prices: Gumroad prices are USD. For a store in PHP, set `price:` under that
store in `config.yml` (e.g. `price: 249`); until then the listing shows your USD
price and asks you to set one. KDP is priced in KDP after it shows the printing
cost.

None of these stores' current rules were checked live — verify fees and rules
before you start selling.
