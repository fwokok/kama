"""Offline English/Chinese glossary and TMX concordance for kama翻译."""
import argparse
import csv
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

GLOSSARY = Path(__file__).resolve().parents[1] / "references" / "terms.csv"
LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def normal(text):
    return re.sub(r"[\s‐‑–-]+", " ", text.casefold()).strip()


def terms():
    with GLOSSARY.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def forms(term):
    """Handle the singulars and plurals used in this glossary."""
    if term.endswith(("ches", "shes", "sses")):
        return {term, term[:-2]}
    if term.endswith(("ch", "sh", "ss")):
        return {term, term + "es"}
    if term.endswith("ies"):
        return {term, term[:-3] + "y"}
    if term.endswith("s"):
        return {term, term[:-1]}
    if term.endswith("y") and term[-2] not in "aeiou":
        return {term, term[:-1] + "ies"}
    return {term, term + "s"}


def search(rows, query, domain=None):
    hits = []
    for row in rows:
        en, zh = normal(row["英文"]), row["中文"]
        variants = forms(en)
        pattern = r"(?<![a-z])(?:" + "|".join(map(re.escape, sorted(variants))) + r")(?![a-z])"
        if query == zh or query in variants:
            tier = 0
        elif re.search(pattern, query) or zh in query:
            tier = 1
        elif query in en or query in zh or query in normal(row["辨析"]):
            tier = 2
        else:
            continue
        rank = (tier, bool(domain and row["领域"] != domain), query not in (en, zh), -len(en))
        hits.append((rank, row))
    seen = set()
    for _, row in sorted(hits, key=lambda item: item[0]):
        key = (row["中文"], row["领域"])
        if key not in seen:
            seen.add(key)
            yield "{英文} → {中文}  [{领域} {来源} #{清洗后句对序号}] {辨析}".format(**row).rstrip()


def tag(node):
    return node.tag.rsplit("}", 1)[-1]


def plain(node):
    pieces = [node.text or ""]
    for child in node:
        if tag(child) not in {"bpt", "ept", "it", "ph"}:
            pieces.append(plain(child))
        pieces.append(child.tail or "")
    return "".join(pieces)


def pairs(path):
    count = 0
    for _, unit in ET.iterparse(path):
        if tag(unit) != "tu":
            continue
        pair = {}
        for variant in unit:
            if tag(variant) != "tuv":
                continue
            lang = variant.get(LANG, variant.get("lang", ""))[:2].lower()
            for seg in variant:
                if tag(seg) == "seg":
                    pair[lang] = " ".join(plain(seg).split())
                    break
        unit.clear()
        if pair.get("en") and pair.get("zh"):
            count += 1
            en, zh = (re.sub(r"</?[a-zA-Z][^<>]*>", "", pair[k]).strip() for k in ("en", "zh"))
            if en and zh:
                yield count, en, zh


def concordance(source, query):
    if source.is_file() and source.suffix.lower() == ".tmx":
        files = [source]
    elif source.is_dir():
        files = sorted(f for f in source.iterdir() if f.is_file() and f.suffix.lower() == ".tmx")
    else:
        files = []
    if not files:
        raise SystemExit("请指定有效的 TMX 文件或包含 TMX 的目录。")
    seen = set()
    readable = 0
    for file in files:
        try:
            for number, en, zh in pairs(file):
                if query not in normal(en) and query not in normal(zh):
                    continue
                if (en, zh) not in seen:
                    seen.add((en, zh))
                    yield f"{file.name} #{number}  {en} → {zh}"
            readable += 1
        except (OSError, ET.ParseError, LookupError, UnicodeError) as error:
            print(f"无法完整读取 {file.name}，{error}", file=sys.stderr)
    if not readable:
        raise SystemExit("没有可完整读取的 TMX 文件。")


def main():
    rows = terms()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", help="英文、中文或待查句子")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--tmx", type=Path, help="在本地 TMX 文件或目录中查例句")
    mode.add_argument("--domain", choices=sorted({r["领域"] for r in rows}), help="优先展示的术语领域")
    parser.add_argument("--limit", type=int, default=10, help="最多显示几条结果")
    args = parser.parse_args()
    query = normal(args.text)
    if not query or args.limit < 1:
        parser.error("请输入查询内容和正整数上限")
    results = concordance(args.tmx, query) if args.tmx else search(rows, query, args.domain)
    count = 0
    for count, line in enumerate(results, 1):
        print(line)
        if count >= args.limit:
            break
    if not count:
        print("本地记忆库未命中。" if args.tmx else "术语库未命中，请结合完整句子和本地 TMX 复核。")


if __name__ == "__main__":
    main()
