from datetime import date

from minivc.leads import Lead, name_key, normalize_domain, quote_matches


def test_domain_forms_match():
    assert normalize_domain("https://www.Acme.ai/about?x=1") == "acme.ai"
    assert normalize_domain("acme.ai") == "acme.ai"
    assert normalize_domain("http://app.acme.ai:8080") == "acme.ai"


def test_two_part_suffix():
    assert normalize_domain("https://www.shalom.co.il/") == "shalom.co.il"


def test_platforms_are_not_company_domains():
    for url in ("https://reddit.com/r/startups/x", "https://x.com/founder", "https://www.linkedin.com/company/acme",
                "https://acme.substack.com/p/launch", "https://techcrunch.com/2026/12/01/acme", "https://github.com/acme"):
        assert normalize_domain(url) is None


def test_app_hosts_are_not_company_domains():  # fix 14
    for url in ("https://acme.vercel.app", "https://acme.netlify.app", "https://acme.github.io/x", "https://acme.pages.dev"):
        assert normalize_domain(url) is None


def test_quote_matches():  # fix 20
    # curly quotes, a non-breaking space, a non-breaking hyphen, an em dash and extra spaces
    page = "Acme “closed” a $1.2M pre‑seed — led by   Precursor"
    assert quote_matches('closed" a $1.2m pre-seed - led by precursor', page)
    assert not quote_matches("raised a Series A", page)
    assert not quote_matches("", page)


def test_bad_input():
    assert normalize_domain(None) is None
    assert normalize_domain("not a url") is None


def test_name_key():
    assert name_key("Acme, Inc.") == name_key("ACME inc") == "acme"
    assert name_key("Acme Labs Ltd") == "acme labs"
    assert name_key("Acme AI") != name_key("Acme")


def test_leads_do_not_share_extra():  # fix 1
    kw = dict(name="Acme", url=None, source="yc", signal="YC W27", kind="both", strength="strong",
              evidence_url="https://www.ycombinator.com/companies/acme", evidence_quote="", country="US",
              seen_at=date(2026, 12, 8))
    a, b = Lead(**kw), Lead(**kw)
    a.extra["round"] = "pre-seed"
    assert b.extra == {}
