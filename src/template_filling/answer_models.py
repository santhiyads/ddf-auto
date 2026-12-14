"""The SHAPE of every model answer, as Pydantic models (user 2026-12-11).

Pydantic checks the shape only: a value is text, a line is a number, a product number is a number.
Whether a value is TRUE is still decided by the quote checks (answer_checks.accept_answer,
template_file.encode_value). One broken item is dropped; the other items of the answer are kept.

    FieldAnswer      {"value", "line"} of one field          fill_by_model, write_marketing
    BatchAnswer      {"p": [{"n", "a": [{"f","v","l"}]}]}   batch_fill (its Gemini responseSchema too)
    OnlineItem/OnlineHQ  {"f","v","u","q"} / {"c","u","q"}  online_answer
    MarketingPart    {"n", "value", "line"}                  write_marketing (group call)
    UsageRow         one row of output/logs/token_usage.csv usage_ledger"""
from typing import Optional, Union

from pydantic import BaseModel, ConfigDict, ValidationError, field_validator


class _Lenient(BaseModel):
    """Extra keys are ignored; '12' is read as 12; a value given as a number is read as text."""
    model_config = ConfigDict(extra="ignore", coerce_numbers_to_str=True, str_strip_whitespace=True)


def _line_number(value) -> int:
    """A line number the model wrote: 12, '12', '[12]', 'L12'; anything else -> 0 (no line)."""
    digits = "".join(c for c in str(value if value is not None else "") if c.isdigit())
    return int(digits) if digits and len(digits) < 7 else 0


def _line_or_lines(value):
    """One line (12) or several ([8, 12]: the quote checks join them)."""
    if isinstance(value, (list, tuple)):
        return [n for n in (_line_number(x) for x in value) if n]
    return _line_number(value)


# ---------------------------------------------------------------- one field
class FieldAnswer(_Lenient):
    """Other keys the model adds ('quote', 'page') are kept: the quote checks read them."""
    model_config = ConfigDict(extra="allow", coerce_numbers_to_str=True, str_strip_whitespace=True)
    value: str = ""
    line: Union[int, list[int]] = 0

    @field_validator("line", mode="before")
    @classmethod
    def _line(cls, v):
        return _line_or_lines(v)


def field_answer(raw):
    """The answer of one field as {'value', 'line'}; a bare value stays as it is (the batch reader finds
    its line); None when the shape is unusable (a list, a dict without a value)."""
    if raw is None or isinstance(raw, (str, int, float)):
        return raw
    if not isinstance(raw, dict) or "value" not in raw:
        return None
    try:
        return FieldAnswer.model_validate(raw).model_dump(exclude_unset=True)   # no 'line' added when absent
    except ValidationError:
        return None


# ---------------------------------------------------------------- the Gemini group call (batch_fill)
class BatchItem(_Lenient):
    """f = field, v = value, l = line number (all required, as the responseSchema forces them)."""
    f: str
    v: str
    l: int  # noqa: E741  (the short key the prompt asks for)

    @field_validator("l", mode="before")
    @classmethod
    def _line(cls, v):
        return _line_number(v)


class BatchProduct(_Lenient):
    n: int
    a: list[BatchItem]


class BatchAnswer(_Lenient):
    p: list[BatchProduct]


def batch_product(raw):
    """One {"n", "a"} of a batch answer, its broken items dropped; None when n itself is unusable."""
    if not isinstance(raw, dict):
        return None
    items = [x for x in (valid(BatchItem, i) for i in raw.get("a") or []) if x is not None and x.f]
    try:
        return BatchProduct(n=raw.get("n"), a=items)
    except ValidationError:
        return None


# ---------------------------------------------------------------- the online answer
class OnlineItem(_Lenient):
    f: str
    v: str = ""
    u: str = ""
    q: str = ""


class OnlineHQ(_Lenient):
    c: str
    u: str = ""
    q: str = ""


# ---------------------------------------------------------------- the marketing text
class MarketingPart(_Lenient):
    n: int
    value: str = ""
    line: int = 0

    @field_validator("line", mode="before")
    @classmethod
    def _line(cls, v):
        return _line_number(v)


# ---------------------------------------------------------------- the token log
class UsageRow(BaseModel):
    """One row of token_usage.csv: every column present, numbers as numbers."""
    model_config = ConfigDict(extra="forbid")
    time: str
    run: str
    products: str
    provider: str
    model: str
    key: str
    paid: bool
    tokens_in: int = 0
    tokens_cached: int = 0
    tokens_out: int = 0
    tokens_thinking: int = 0
    searches: int = 0
    seconds: float = 0.0
    finish: str = ""
    cost_usd: float = 0.0
    cost_inr: float = 0.0
    paid_spent_inr: float = 0.0
    paid_left_inr: float = 0.0
    cost_if_paid_inr: float = 0.0       # free-key / Groq test call priced as the paid Google key (user 2026-12-14)

    @field_validator("tokens_in", "tokens_cached", "tokens_out", "tokens_thinking", "searches", mode="before")
    @classmethod
    def _count(cls, v):
        try:
            return int(v or 0)
        except (TypeError, ValueError):
            return 0

    def csv_row(self) -> list:
        d = self.model_dump()
        d["paid"] = "yes" if self.paid else "no"
        for k in ("cost_usd",):
            d[k] = round(d[k], 6)
        for k in ("cost_inr", "paid_spent_inr", "paid_left_inr", "cost_if_paid_inr"):
            d[k] = round(d[k], 4)
        d["seconds"] = round(d["seconds"], 1)
        return list(d.values())


# ---------------------------------------------------------------- helpers
def valid(model, raw) -> Optional[BaseModel]:
    """model(raw), or None when raw does not have the shape."""
    try:
        return model.model_validate(raw)
    except ValidationError:
        return None


def gemini_schema(model) -> dict:
    """A Pydantic model as Gemini's responseSchema (OpenAPI subset: OBJECT / ARRAY / STRING / INTEGER,
    'required' = the fields without a default)."""
    full = model.model_json_schema()
    defs = full.get("$defs", {})

    def convert(node):
        if "$ref" in node:
            return convert(defs[node["$ref"].split("/")[-1]])
        kind = node.get("type")
        if kind == "object":
            props = node.get("properties", {})
            out = {"type": "OBJECT"}
            if node.get("required"):
                out["required"] = list(node["required"])
            out["properties"] = {k: convert(v) for k, v in props.items()}
            return out
        if kind == "array":
            return {"type": "ARRAY", "items": convert(node["items"])}
        return {"type": {"string": "STRING", "integer": "INTEGER", "number": "NUMBER",
                         "boolean": "BOOLEAN"}[kind]}

    return convert(full)
