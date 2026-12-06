"""Is a piece of page text the product's own description?

Rejected: promotions ('% off', 'add to cart'), text about the shop ('We are a fine wine merchant'),
critics' tasting notes ('Wine Advocate 95/100'), spec lists, non-Latin text. The promotion and
shop-text patterns are in temporary_rules.py (MARKETING_REJECT, SHOP_TEXT)."""
import html
import re

from bs4 import BeautifulSoup

import temporary_rules as rules

ENGLISH_WORDS = ("the", "and", "with", "of", "a", "to", "in", "for", "is", "this", "its", "your", "an")


def clean_spaces(text, limit=600) -> str:
    """One line, single spaces, at most `limit` characters."""
    return " ".join(str(text or "").split())[:limit]


def marketing_text(text) -> str:
    """Product description prose, cleaned: HTML removed, promotions and non-English text rejected."""
    t = BeautifulSoup(html.unescape(html.unescape(str(text or ""))), "html.parser").get_text(" ", strip=True)
    t = " ".join(t.split())
    if not 80 <= len(t) <= 3000 or re.search(rules.MARKETING_REJECT, t, re.I):
        return ""
    # a spec list ('Finish: Natural, Satin Formulation: Balm Colour: ...') is not marketing prose,
    # also glued lists: 'Finish: Natural, SatinFormulation: Balm, StickBenefits: ...'
    labels = len(re.findall(r"[A-Z][a-z][A-Za-z /&-]{0,24}\s?:\s", t))
    sentences = len(re.findall(r"[a-z][.!?](?:\s|$)", t))
    if labels >= 3 and sentences < labels:
        return ""
    # shop boilerplate, not this product's text
    if re.match(r"^(everything you need to know|discover our|shop (?:the|our)|browse|welcome to)", t, re.I):
        return ""
    words = re.findall(r"[a-z]+", t.lower())
    english = sum(w in ENGLISH_WORDS for w in words)
    if len(words) < 12 or english < max(2, len(words) // 25):
        return ""
    if is_shop_text(t) or is_critic_note(t) or not is_latin_text(t):
        return ""
    return cut_text(t, 1500)


def is_latin_text(text) -> bool:
    """Text in Latin letters (English / European pages); Cyrillic, Arabic, CJK ... text is not used."""
    letters = [ch for ch in str(text or "") if ch.isalpha()]
    return not letters or sum(ord(ch) < 0x250 for ch in letters) / len(letters) >= 0.9


def cut_text(text, limit) -> str:
    """At most `limit` characters, cut at the last sentence end (or else the last word) - never mid-word."""
    text = str(text or "")
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "), cut.rfind(".\n"))
    if end >= limit // 2:
        return cut[:end + 1]
    space = cut.rfind(" ")
    return cut[:space] if space > 0 else cut


def is_shop_sentence(sentence) -> bool:
    """One description sentence about buying, not the product ('Processing time: 1-3 business days')."""
    return bool(re.search(rules.SHOP_SENTENCE, str(sentence or "").strip(), re.I)) or is_shop_text(sentence)


def is_shop_text(text) -> bool:
    """Text about the shop ('We are a Fine Wine merchant ...', 'Compare the best price'), not the product."""
    return bool(re.search(rules.SHOP_TEXT, str(text or ""), re.I))


def is_critic_note(text) -> bool:
    """A critic's tasting note ('In bottle, the 2022 ... than I anticipated', 'Wine Advocate 95-97/100'):
    a review, not the product's own description."""
    t = str(text or "")
    if re.match(r"""^\s*(?:["“”]|(?:RP|WA|JS|WS|JR|VM|JD|NM|AG)\s?\d{2,3}\b)""", t):
        return True                   # a quoted review / a critic's score first ('RP100 "One of ...')
    return bool(re.search(r"(?:^|[\s,(])I(?:'ve|'m| have| had| was| am| think| expect| anticipated)?\s", t)
                or re.search(r"\b(?:wine advocate|james suckling|vinous|jancis robinson|wine spectator|jeb dunnuck|"
                             r"robert parker|antonio galloni|neal martin|lisa perrotti)\b|\b\d{2,3}\s*-?\s*\d{0,3}\s*/\s*100\b|"
                             r"\b\d{2,3}\s*(?:points|pts)\b", t, re.I))


def is_product_prose(text, min_words=6) -> bool:
    """Free text that reads like a sentence about the product: enough words, not shop text,
    not a heading ('Vintages 1998-2021')."""
    t = " ".join(str(text or "").split())
    words = re.findall(r"[A-Za-zÀ-ÿ]+", t)
    return len(words) >= min_words and sum(w.islower() for w in words) >= 3 and not is_shop_text(t)
