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


def selling_presentation(name, presentations):
    if not key(name).startswith("budin "):
        unit = next((p for p in presentations if key(p) in {"unidad", "1 unidad", "individual", "porcion"}), None)
        if unit:
            return unit
    return default_presentation(presentations)


def tile_label(name, presentation, prices):
    if len(prices) == 1 and not key(name).startswith("budin "):
        return name
    return f"{name} · {presentation}"


def search_catalog(available, query):
    terms = key(query).split()
    return [
        (name, selling_presentation(name, available[name]))
        for name in sorted(available, key=key)
        if all(term in key(name) for term in terms)
    ]


def shortcuts(available):
    # Families to keep within one tap; resolve against current catalog, not a second price list.
    by_name = sorted(available, key=key)
    rules = (
        lambda n: n == "cafe grande",
        lambda n: n.startswith("alfajor") and "maicena" in n,
        lambda n: n.startswith("budin ") and ("marmolado" in n or "chocolate" in n),
        lambda n: n.startswith("scone") and "queso" in n,
        lambda n: n.startswith("budin "),
        lambda n: n == "cafe chico",
    )
    out = []
    used = set()
    used_budin = False
    for rule in rules:
        name = next((n for n in by_name if n not in used and rule(key(n)) and not (used_budin and key(n).startswith("budin "))), None)
        if name is not None:
            out.append((name, selling_presentation(name, available[name])))
            used.add(name)
            used_budin = used_budin or key(name).startswith("budin ")
        if len(out) == 4:
            break
    return out


def companion_label(presentation, quantity, companion, companion_presentation):
    # The existing report strips everything after " + " to interpret the primary item.
    # Keep the billed sale as one row with readable component detail.
    return f"{presentation} + {quantity}× {companion} ({companion_presentation})"
