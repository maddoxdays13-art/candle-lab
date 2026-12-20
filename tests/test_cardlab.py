"""Card scraper parsing tests (no network)."""
from cardlab import detail, pricecharting as pc

PRICE_ROW = """
<tr id="product-630417" data-product="630417">
  <td class="image"><a href="x"><img class="photo" loading="lazy" src="https://storage.googleapis.com/images.pricecharting.com/abc123/60.jpg" /></a></td>
  <td class="title" title="630417"><a href="/game/pokemon-base-set/charizard-4">Charizard #4</a></td>
  <td class="price numeric used_price"><span class="js-price">$353.12</span></td>
  <td class="price numeric cib_price"><span class="js-price">$2,460.35</span></td>
  <td class="price numeric new_price"><span class="js-price"></span></td>
</tr>
<form method="POST" action="" class="next_page js-next-page">
  <input type="hidden" name="sort" value="popularity" />
  <input type="hidden" name="cursor" value="150" />
</form>
"""

POP_ROW = """
<tr id="product-630417" data-product="630417">
  <td class="title" title="630417"><a href="/pop/item/pokemon-base-set/charizard-4">Charizard #4</a></td>
  <td class="pop-value" style="--val:0.1">17,851</td>
  <td class="pop-value" style="--val:0.1">16,981</td>
  <td class="pop-value" style="--val:0.1">15,932</td>
  <td class="pop-value" style="--val:0.1">8,457</td>
  <td class="pop-value" style="--val:0.1">490</td>
  <td class="pop-value" style="--val:0.1">99,255</td>
</tr>
"""


def test_money():
    assert pc.money("$1,234.50") == 1234.5
    assert pc.money("") is None and pc.money("-") is None and pc.money(None) is None


def test_price_rows():
    rows = pc.parse_price_rows(PRICE_ROW)
    assert rows == {630417: {"slug": "charizard-4", "name": "Charizard #4", "img": "abc123",
                             "raw": 353.12, "psa9": 2460.35, "psa10": None}}


def test_next_form():
    assert pc.next_form(PRICE_ROW) == {"sort": "popularity", "cursor": "150"}
    assert pc.next_form("<html></html>") is None


def test_pop_rows():
    rows = pc.parse_pop_rows(POP_ROW)
    assert rows[630417]["pop"] == [17851, 16981, 15932, 8457, 490, 99255]


def test_set_list_skips_menu():
    page = ('<a href="/console/nes">NES</a><div class="home-box all">'
            '<a href="/console/pokemon-base-set">x</a><a href="/console/pokemon-japanese-leaders%27-stadium">y</a>'
            '<a href="/console/pokemon-base-set">dup</a></div>')
    assert pc.parse_set_list(page) == ["pokemon-base-set", "pokemon-japanese-leaders'-stadium"]


def test_card_page_and_trends():
    month = 30.44 * 86400 * 1000
    pts = [[int(i * month), 1000 + i * 100] for i in range(40)]
    page = ('VGPC.pop_data = {"cgc":[0,0,0,0,0,0,0,0,0,1],"psa":[1,1,1,1,1,1,1,1,2,10]};\n'
            'VGPC.chart_data = {"used":' + str(pts).replace(" ", "") + '};')
    info = pc.parse_card_page(page)
    assert info["pop"]["psa"][9] == 10
    t = detail.trends(info["history"])
    assert t["raw"]["now"] == 49.0
    assert t["raw"]["y1"] == round(4900 / 3700 - 1, 4)
    assert t["psa10"]["now"] is None


def test_sitemap_sets():
    xml = ('<url><loc>https://www.pricecharting.com/console/pokemon-base-set</loc></url>'
           '<url><loc>https://www.pricecharting.com/console/pokemon-base-set?sort=name</loc></url>'
           '<url><loc>https://www.pricecharting.com/console/pokemon-japanese-leaders%27-stadium</loc></url>'
           '<url><loc>https://www.pricecharting.com/game/pokemon-base-set/charizard-4</loc></url>')
    assert pc.parse_sitemap_sets(xml) == ["pokemon-base-set", "pokemon-japanese-leaders'-stadium"]


def test_sales_counts_filter_wrong_cards():
    from datetime import date
    from cardlab.sales import parse_sales, summarize

    def row(d, title, price):
        return (f'<tr id="ebay-1"><td class="date">{d}</td><td class="title">'
                f'<a class="js-ebay-completed-sale" href="#">{title}</a> [eBay]</td>'
                f'<td class="numeric"><span class="js-price" >${price}</span></td></tr>')
    page = ('<div class="completed-auctions-manual-only"><table>'
            + row("2026-11-01", "Pikachu 108/BW-P PSA 10", "4,000.00")
            + row("2026-10-01", "Pikachu #108 PSA 10", "4,200.00")
            + row("2026-09-01", "Pikachu 163/BW-P PSA 10", "900.00")      # wrong card
            + row("2026-08-01", "Pikachu SM-P #108 PSA 10", "340.00")     # wrong card, odd price
            + row("2025-01-01", "Pikachu 108/BW-P PSA 10", "3,900.00")    # older than a year
            + '</table></div><div class="completed-auctions-new"><table>'
            + row("2026-07-01", "Pikachu 108/BW-P PSA 8", "450.00")
            + row("2026-06-01", "Pikachu 108/BW-P BGS 8", "300.00")       # not PSA
            + '</table></div>')
    rec = summarize(parse_sales(page), "Pikachu [Holo] #108/BW-P", date(2026, 12, 3))
    assert rec["n_p10"] == 2 and rec["cap_p10"] is False
    assert rec["n_g8"] == 1 and rec["p8"] == 450.0


def test_condition_from_title():
    from cardlab.sales import condition, conditions
    assert condition("Pikachu 108/BW-P Japanese LP") == "lp"
    assert condition("Pikachu 108/BW-P Heavy Play") == "hp"
    assert condition("Pikachu 163/BW-P 2012 HP 60 Japanese") is None  # hit points
    assert condition("Charizard 120 HP holo") is None
    assert condition("Charizard NM-LP") is None and condition("Charizard LP/MP") is None
    assert condition("Blastoise creased") == "dmg"
    rows = [("2026-11-01", "x LP", 90.0), ("2026-10-01", "x LP", 100.0), ("2026-09-01", "x MP", 60.0),
            ("2024-01-01", "x MP", 10.0), ("2026-09-02", "x", 70.0)]
    assert conditions(rows, "2025-12-05") == {"lp": [95.0, 2], "mp": [60.0, 1]}


def test_grade_prices_and_year():
    from cardlab.sales import parse_grades, release_year
    page = ('<div id="full-prices"><table><tr><td>Ungraded</td><td class="price js-price">$355.85</td></tr>'
            '<tr><td>Grade 1</td><td class="price js-price">-</td></tr>'
            '<tr><td>Grade 2</td><td class="price js-price">$273.00</td></tr>'
            '<tr><td>Grade 9.5</td><td class="price js-price">$6,500.00</td></tr></table></div>'
            '<td class="details" itemprop="datePublished"> January 9, 1999 </td>')
    assert parse_grades(page) == [None, 273.0, None, None, None, None, None, None, None, 6500.0]
    assert release_year(page) == 1999
    assert release_year('<td class="details" itemprop="datePublished"> none </td>') is None


def _deal_index():
    from cardlab import deals
    idx = deals.Index.__new__(deals.Index)
    idx.by_num = {}
    cards = [  # (card, set slug, set name, sales)
        ({"id": 1, "name": "Charizard #4", "raw": 300, "psa9": 2700, "psa10": 26000}, "pokemon-base-set", "Base Set",
         {"psa": [None] * 7 + [[1225, 5]], "cond": {"nm": [672, 4]}}),
        ({"id": 2, "name": "Charizard [Shadowless] #4", "raw": 900, "psa9": 9000, "psa10": 90000}, "pokemon-base-set", "Base Set", None),
        ({"id": 3, "name": "Charizard [Black Dot Error] #4", "raw": 400, "psa9": 3000, "psa10": 30000}, "pokemon-base-set", "Base Set", None),
        ({"id": 4, "name": "Charizard #4", "raw": 150, "psa9": 250, "psa10": 450}, "pokemon-chinese-base-set", "Chinese Base Set", None),
        ({"id": 5, "name": "Pikachu #4", "raw": 16, "psa9": 150, "psa10": 1500}, "pokemon-promo", "Promo", None),
        ({"id": 6, "name": "Charizard #4", "raw": 125, "psa9": 230, "psa10": 440}, "pokemon-celebrations", "Celebrations", None),
    ]
    for card, slug, name, sale in cards:
        idx._add(card, "pokemon", slug, name, sale, 20)
    return deals, idx


def test_deal_matcher_picks_the_right_card():
    deals, idx = _deal_index()
    m = lambda t: (idx.match(t) or {}).get("id")
    assert m("1999 Pokemon Base Set Charizard 4/102 Holo PSA 8") == 1
    assert m("Pokemon Base Set Shadowless Charizard #4 PSA 2") == 2
    assert m("Charizard 4/102 Base Set Black Dot Error PSA 7") == 3
    assert m("Chinese Base Set Charizard #4 PSA 10") == 4
    assert m("Charizard 4/102 Celebrations Classic Collection PSA 10") == 6
    assert m("Pikachu Black Star Promo #4 PSA 9") == 5
    assert m("Pikachu 4/102 Base Set PSA 9") is None          # promo card needs "promo" in the title
    assert m("Charizard #4 PSA 9") is None                    # no set named: could be any of them
    assert m("Charizard 4/102 Base Set Japanese PSA 9") is None


def test_deal_check():
    deals, idx = _deal_index()
    item = lambda t, bid, ship=0: {"title": t, "itemId": "x", "currentBidPrice": {"value": str(bid)},
                                   "shippingOptions": [{"shippingCost": {"value": str(ship)}}]}
    d = deals.check(idx, item("1999 Pokemon Base Set Charizard 4/102 Holo PSA 8", 800, 20), 20, 0.25)
    assert d and d["comp"] == 1225 and d["basis"] == "PSA 8" and d["max_bid"] == round(1225 * 0.75 - 20, 2)
    assert deals.check(idx, item("1999 Pokemon Base Set Charizard 4/102 Holo PSA 8", 1000), 20, 0.25) is None
    raw = deals.check(idx, item("Charizard 4/102 Base Set Holo", 200), 20, 0.25)
    assert raw and raw["comp"] == 300                         # raw without "NM" gets the lower raw price
    assert deals.check(idx, item("Charizard 4/102 Base Set Holo NM", 200), 20, 0.25)["comp"] == 672
    assert deals.check(idx, item("Charizard 4/102 Base Set Holo LP", 50), 20, 0.25) is None
    assert deals.check(idx, item("Charizard 4/102 Base Set BGS 9", 50), 20, 0.25) is None
    assert deals.check(idx, item("Charizard 4/102 Base Set PSA 8 lot of 3", 50), 20, 0.25) is None
    assert deals.check(idx, item("Charizard 4/102 Base Set PSA 10 ready", 50), 20, 0.25) is None
