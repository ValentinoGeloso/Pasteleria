"""Read-only catalog helpers for sale entry. The caller owns persistence."""
from decimal import Decimal, InvalidOperation
import re
import unicodedata


def key(text):
    text = "".join(c for c in unicodedata.normalize("NFKD", str(text)) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def options(catalog):
    result = {}
    for name, recipe in catalog.items():
        choices = {}
        for label, price in (recipe.get("precios") or {}).items():
            try:
                parsed = Decimal(str(price))
            except (InvalidOperation, ValueError, TypeError):
                continue
            if parsed.is_finite() and parsed > 0:
                choices[label] = parsed
        if choices:
            result[name] = choices
    return result


def families(available):
    budines = {n: p for n, p in available.items() if key(n).split()[:1] == ["budin"]}
    by_format = {}
    for name, presentations in budines.items():
        for original in presentations:
            normalized = key(original)
            group = "Entero" if normalized.startswith("entero") else "Porción" if normalized.startswith("porcion") else original
            by_format.setdefault(group, {})[name] = original
    ordered = sorted(by_format, key=lambda k: ({"Entero": 0, "Porción": 1}.get(k, 2), key(k)))
    return {k: by_format[k] for k in ordered}


def default_presentation(presentations):
    return min(presentations, key=lambda p: (0 if key(p).startswith("entero") else 1, key(p)))


def shortcuts(available):
    priorities = ["cafe grande", "alfajor de maicena", "scone de queso", "cafe chico"]
    out = []
    for target in priorities:
        name = next((n for n in available if key(n) == target), None)
        if name is not None:
            out.append((name, default_presentation(available[name])))
    return out


def companion_label(presentation, quantity, companion, companion_presentation):
    # The existing report strips everything after " + " to interpret the primary item.
    # Keep the billed sale as one row with readable component detail.
    return f"{presentation} + {quantity}× {companion} ({companion_presentation})"
