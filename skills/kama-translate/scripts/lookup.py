"""kama翻译 · 离线查词、书稿扫描和本地英中 TMX 检索。"""
import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path
from xml.etree import ElementTree as ET

GLOSSARY = Path(__file__).resolve().parents[1] / "references" / "terms.csv"
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
SPACE = re.compile(r"[\s‐‑‒–—−-]+")
TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)?|\d+(?::\d+)?|[\u4e00-\u9fff]+|[^\s]", re.I | re.ASCII)
HAN = re.compile(r"[\u4e00-\u9fff]")
UNITS = {"N", "J", "W", "kN", "Hz", "kg", "rad"}


def normal(text):
    text = unicodedata.normalize("NFKC", text).replace("’", "'").replace("‘", "'")
    return SPACE.sub(" ", text.casefold().replace("\u00ad", "")).strip()


def terms():
    with GLOSSARY.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def split(text):
    return [x.strip() for x in text.split("；") if x.strip()]


def fields(row):
    return dict(item.split("=", 1) for item in split(row["分域译名"]))


def choices(row):
    return ([row["中文"]] + split(row["中文别名"]) + list(fields(row).values())
            + split(row["记忆库译形"]))


def forms(word):
    """Add only simple inflections. Irregular names also use explicit CSV aliases."""
    yield word
    end = word.split()[-1]
    if end in {"mass", "harness", "compass", "stress", "gas", "process", "class"}:
        yield word + "es"
    elif end == "axis":
        yield word[:-2] + "es"
    elif end == "knife":
        yield word[:-2] + "ves"
    elif end == "teeth":
        yield word[:-5] + "tooth"
    elif end.endswith("s") or not end.isalpha() or len(end) == 1:
        return
    elif end.endswith(("ch", "sh", "x", "z")):
        yield word + "es"
    elif end.endswith("y") and end[-2] not in "aeiou":
        yield word[:-1] + "ies"
    else:
        yield word + "s"


def tokens(text):
    return tuple(TOKEN.findall(normal(text)))


def label(row, domain=None):
    return fields(row).get(domain, row["中文"])


def format_hit(row, domain=None):
    where = row["来源"]
    if row["清洗后句对序号"]:
        where += " #" + row["清洗后句对序号"]
    elif row["英文PDF页"]:
        where += " 英 p." + row["英文PDF页"] + " 中 " + row["中文PDF页或段"]
    if domain in fields(row):
        refs = dict(item.split("=", 1) for item in split(row.get("分域依据", "")))
        where = refs.get(domain, where)
    domain_label = domain if domain in fields(row) else row["领域"]
    gloss = label(row, domain)
    variants = "  " + row["分域译名"] if row["分域译名"] else ""
    note = "  " + row["辨析"] if row["辨析"] else ""
    return (f"{row['英文']} → {gloss}  [{domain_label} {where} · {row['译名依据']}]"
            + variants + note)


class Glossary:
    def __init__(self, rows):
        self.rows = rows
        self.en = defaultdict(list)
        self.zh = defaultdict(list)
        self.lengths = defaultdict(set)
        self.max_zh = 0
        self.domains = set()
        self.longer = []
        for i, row in enumerate(rows):
            self.domains.add(row["领域"])
            self.domains.update(fields(row))
            english = [row["英文"]] + split(row["英文别名"])
            chinese = choices(row)
            self.longer.append([normal(v) for v in english + chinese if v])
            for word in english:
                value = normal(word)
                variants = [value] if word in UNITS else forms(value)
                for variant in variants:
                    key = tokens(variant)
                    if key and i not in self.en[key]:
                        self.en[key].append(i)
                        self.lengths[key[0]].add(len(key))
            for word in chinese:
                if word:
                    value = normal(word)
                    if i not in self.zh[value]:
                        self.zh[value].append(i)
                    self.max_zh = max(self.max_zh, len(value))

    def exact(self, query):
        return list(dict.fromkeys(self.en.get(tokens(query), []) + self.zh.get(normal(query), [])))

    def scan(self, text):
        """Longest left-to-right match, retaining ties and repeated concepts only once."""
        words = tokens(text)
        done = set()
        pos = 0
        while pos < len(words):
            head = words[pos]
            step = 1
            for size in sorted(self.lengths.get(head, ()), reverse=True):
                part = words[pos:pos + size]
                if len(part) != size or part not in self.en:
                    continue
                # Ignore isolated unit letters in prose, but accept e.g. 15 kN and 10 N.
                if size == 1 and len(head) == 1 and not (pos and words[pos - 1].isdigit()):
                    continue
                for i in self.en[part]:
                    if i not in done:
                        done.add(i)
                        yield i
                step = size
                break
            pos += step
        if HAN.search(text):
            compact = normal(text)
            pos = 0
            while pos < len(compact):
                for size in range(min(self.max_zh, len(compact) - pos), 1, -1):
                    value = compact[pos:pos + size]
                    if value not in self.zh:
                        continue
                    for i in self.zh[value]:
                        if i not in done:
                            done.add(i)
                            yield i
                    pos += size
                    break
                else:
                    pos += 1

    def find(self, query, domain=None, related=False, scan_only=False):
        target = normal(query)
        exact = [] if scan_only else self.exact(query)
        seen = set()
        if exact:
            ranked = sorted(exact, key=lambda i: (
                bool(domain and domain not in fields(self.rows[i]) and self.rows[i]["领域"] != domain),
                target not in (normal(self.rows[i]["英文"]), normal(label(self.rows[i], domain))),
                self.rows[i]["英文"].casefold()))
            for i in ranked:
                seen.add(i)
                yield self.rows[i]
        else:
            for i in self.scan(query):
                seen.add(i)
                yield self.rows[i]
        if scan_only or (seen and not related):
            return
        if len(target) < 2:
            return
        more = [i for i, data in enumerate(self.longer)
                if i not in seen and any(target in word for word in data)]
        more.sort(key=lambda i: (bool(domain and self.rows[i]["领域"] != domain),
                                 len(self.rows[i]["英文"]), self.rows[i]["英文"].casefold()))
        for i in more:
            yield self.rows[i]


def search(rows, query, domain=None):
    for row in Glossary(rows).find(query, domain):
        yield format_hit(row, domain)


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



def stats(rows):
    return {
        "主词条": len(rows),
        "英文别名": sum(len(split(row["英文别名"])) for row in rows),
        "分域词条": sum(bool(row["分域译名"]) for row in rows),
        "译名依据": dict(sorted(Counter(row["译名依据"] for row in rows).items())),
        "代表来源": dict(sorted(Counter(row["来源"] for row in rows).items())),
    }


def main():
    rows = terms()
    index = Glossary(rows)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", help="英文、中文、缩写或整句")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stats", action="store_true", help="核对本地版本的词条统计")
    mode.add_argument("--scan", type=Path, metavar="FILE", help="扫描 UTF-8 纯文本，按出现顺序列出术语")
    mode.add_argument("--tmx", type=Path, help="在本地单个 TMX 或目录中按原词串检索例句")
    parser.add_argument("--domain", choices=sorted(index.domains), help="优先选用指定领域的译名")
    parser.add_argument("--limit", type=int, help="限制结果数，默认查词 10 条，文件扫描不限")
    parser.add_argument("--related", action="store_true", help="附列包含本词的复合词")
    parser.add_argument("--json", action="store_true", help="输出结构化结果，含出处及定位信息")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit 应为正整数")
    if args.stats:
        print(json.dumps(stats(rows), ensure_ascii=False, indent=2))
        return
    if args.scan:
        if args.text or args.related:
            parser.error("--scan 仅接受一个文件，不同时使用查询词或 --related")
        try:
            query = args.scan.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            parser.error(f"无法按 UTF-8 读取文件，{error}")
    else:
        query = args.text or ""
    if not normal(query):
        parser.error("请输入非空查询或选择一个非空文本文件。")
    limit = args.limit if args.limit is not None else (None if args.scan else 10)
    if args.tmx:
        if args.domain or args.related:
            parser.error("--tmx 检索原文，不支持 --domain 或 --related")
        results = list(islice(concordance(args.tmx, normal(query)), limit))
        formatted = results
    else:
        results = list(islice(index.find(query, args.domain, args.related, bool(args.scan)), limit))
        formatted = [format_hit(row, args.domain) for row in results]
        if args.json:
            results = [dict(row, 当前译名=label(row, args.domain)) for row in results]
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    elif formatted:
        print("\n".join(formatted))
    else:
        print("本地记忆库未命中。" if args.tmx else "术语库未命中，请结合上下文和书稿复核。")


if __name__ == "__main__":
    main()
