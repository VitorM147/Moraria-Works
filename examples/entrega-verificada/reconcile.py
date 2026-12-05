"""Conciliação exata por referência única. Valores decimais com ponto."""
import argparse
import csv
import json
import re
from decimal import Decimal
from pathlib import Path


def load(path):
    entries = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != ["id", "valor"]:
            raise ValueError("Cabeçalho esperado: id,valor")
        for line, row in enumerate(rows, 2):
            key = (row["id"] or "").strip()
            value = row["valor"] or ""
            if None in row or not key or key in entries or not re.fullmatch(r"-?\d{1,15}(\.\d{1,2})?", value):
                raise ValueError(f"Linha {line}: referência vazia/duplicada ou valor inválido")
            entries[key] = Decimal(value)
    return entries


def compare(left, right):
    result = []
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        state = ("somente_extrato" if a is None else "somente_vendas" if b is None
                 else "confere" if a == b else "divergente")
        result.append(dict(id=key, vendas=None if a is None else str(a),
                           extrato=None if b is None else str(b), resultado=state))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vendas")
    parser.add_argument("extrato")
    args = parser.parse_args()
    print(json.dumps(compare(load(args.vendas), load(args.extrato)), indent=2, ensure_ascii=False))
