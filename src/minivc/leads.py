"""The lead format every source writes, and the rules for recognizing the same company.

- `Lead`: one sighting of a company by one source, with the evidence for it
- `normalize_domain`: turns any form of a website address into the company's own domain
  ("https://www.Acme.ai/about" -> "acme.ai"), or None for platforms like reddit.com
- `name_key`: turns a company name into a matching key ("Acme, Inc." -> "acme")
- `quote_matches`: checks a quote really appears in a page's text
No AI and no internet: plain rules only.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from typing import Literal
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Lead:
    name: str
    url: str | None  # the company's website if known; may be a platform link, which normalize_domain rejects
    source: str  # "yc", "hunter:us_news", ...
    signal: str  # short label, e.g. "YC W27" or "closed $1.2M pre-seed"
    kind: Literal["timing", "quality", "both"]
    strength: Literal["strong", "medium", "weak"]
    evidence_url: str  # the page that proves the signal
    evidence_quote: str  # exact words from that page ("" for feeds)
    country: str | None  # "US", "IL", ... or None if unknown
    seen_at: date
    extra: dict = field(default_factory=dict)  # e.g. yc_slug, amount_usd, round, investors


# Country endings where the company buys three pieces, not two: shalom.co.il, not co.il
TWO_PART_SUFFIXES = frozenset({"co.il", "org.il", "ac.il", "net.il", "gov.il", "co.uk", "org.uk", "com.au"})

# Sites that host many people's content. A link here is where we found a company, never its own website.
# Matching is on the registrable domain, so every subdomain is covered (acme.substack.com -> substack.com).
PLATFORM_DOMAINS = frozenset({
    # social and community
    "reddit.com", "redd.it", "x.com", "twitter.com", "t.co", "linkedin.com", "lnkd.in", "facebook.com",
    "instagram.com", "threads.net", "tiktok.com", "youtube.com", "youtu.be", "bsky.app", "discord.com",
    "discord.gg", "t.me", "quora.com", "producthunt.com", "indiehackers.com",
    # blog and newsletter hosts
    "substack.com", "medium.com", "notion.site", "notion.so", "wordpress.com", "beehiiv.com", "ghost.io",
    "blogspot.com", "hashnode.dev", "mirror.xyz", "tumblr.com", "gitbook.io",
    # news and press wires the hunters read
    "techcrunch.com", "venturebeat.com", "businessinsider.com", "forbes.com", "bloomberg.com", "reuters.com",
    "wsj.com", "nytimes.com", "theinformation.com", "axios.com", "fortune.com", "cnbc.com", "siliconangle.com",
    "prnewswire.com", "businesswire.com", "globenewswire.com", "accesswire.com", "einpresswire.com",
    "finsmes.com", "builtin.com", "builtinnyc.com", "technical.ly", "alleywatch.com",
    "geektime.com", "geektime.co.il", "calcalistech.com", "globes.co.il", "timesofisrael.com", "jpost.com",
    "haaretz.com", "vccafe.com",
    # startup directories, funding portals and data sites
    "ycombinator.com", "workatastartup.com", "wellfound.com", "angel.co", "crunchbase.com", "pitchbook.com",
    "cbinsights.com", "tracxn.com", "dealroom.co", "f6s.com", "startupnationcentral.org", "trustmrr.com",
    "betalist.com", "wefunder.com", "republic.com", "startengine.com",
    # events
    "luma.com", "lu.ma", "eventbrite.com", "meetup.com",
    # job boards
    "greenhouse.io", "lever.co", "ashbyhq.com", "workable.com", "indeed.com", "glassdoor.com",
    # code and app hosting
    "github.com", "gitlab.com", "huggingface.co", "github.io", "vercel.app", "netlify.app", "pages.dev",
    "herokuapp.com", "webflow.io", "framer.website", "framer.app", "wixsite.com", "carrd.co", "bubbleapps.io",
    "replit.app", "glitch.me", "fly.dev", "onrender.com", "railway.app", "streamlit.app",
    # general sites and link tools
    "google.com", "apple.com", "wikipedia.org", "archive.org", "bit.ly", "linktr.ee", "calendly.com",
    "docsend.com", "typeform.com",
})

_LABEL = re.compile(r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$")


def normalize_domain(url: str | None) -> str | None:
    """The company's own registrable domain, or None for bad input, IP addresses and platforms."""
    if not url or not url.strip() or " " in url.strip():
        return None
    text = url.strip()
    if "://" not in text:
        text = "http://" + text
    try:
        host = urlsplit(text).hostname  # lowercased, without port
    except ValueError:
        return None
    if not host or "." not in host:
        return None
    labels = host.rstrip(".").split(".")
    if not all(_LABEL.match(label) for label in labels) or labels[-1].isdigit():
        return None  # not a real host name (or an IP address)
    keep = 3 if len(labels) >= 3 and ".".join(labels[-2:]) in TWO_PART_SUFFIXES else 2
    domain = ".".join(labels[-keep:])
    if domain in TWO_PART_SUFFIXES or domain in PLATFORM_DOMAINS:
        return None
    return domain


# Legal endings removed from the end of a name only: "Acme Co" -> "acme", but "Co Health" keeps "co"
_LEGAL_SUFFIXES = {"inc", "llc", "ltd", "corp", "co", "gmbh"}


def name_key(name: str) -> str:
    """Lowercase, punctuation removed, trailing legal endings removed, spaces collapsed."""
    words = re.sub(r"[\W_]+", " ", name.lower()).split()
    while len(words) > 1 and words[-1] in _LEGAL_SUFFIXES:
        words.pop()
    return " ".join(words)


_QUOTE_MAP = str.maketrans({
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "′": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"', "″": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "―": "-", "−": "-",
    "﹘": "-", "﹣": "-", "－": "-",
    "​": "", "‌": "", "‍": "", "⁠": "", "﻿": "",  # zero-width characters
})


def _normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(_QUOTE_MAP).lower()
    return " ".join(text.split())  # every run of spaces, tabs, line breaks becomes one space


def quote_matches(quote: str, text: str) -> bool:
    """True if the quote appears in the text, ignoring case, quote and dash styles, and extra spaces."""
    q = _normalize_text(quote)
    return bool(q) and q in _normalize_text(text)
