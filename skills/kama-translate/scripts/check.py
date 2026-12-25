"""离线检查 kama翻译 的词表、查询、分域选择和复合词匹配。"""
import re
import sys

sys.dont_write_bytecode = True
from lookup import (Glossary, by_glossary, choices, entries, fields, format_hit, label, normal,
                    split, stats, terms, tokens)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    rows = terms()
    lex = Glossary(rows)
    seen = {}
    evidence = set()
    matches = 0
    source_lines = {"G5": set(), "G6": set()}
    for i, row in enumerate(rows):
        name = row["英文"]
        require(name and row["中文"] and row["来源"] and row["译名依据"], f"词条不完整 {i+2}")
        evidence.add(row["来源"])
        if row["来源"].startswith("T"):
            require(row["清洗后句对序号"].isdigit() and row["记忆库译形"], f"缺少记忆库定位 {name}")
            total = sum(int(x.split("=")[1]) for x in row["来源分布"].split())
            require(total == int(row["同段共现数"]), f"共现数不同 {name}")
        elif row["来源"].startswith("B"):
            require(row["英文PDF页"] and row["中文PDF页或段"], f"缺少书稿定位 {name}")
        else:
            require(row["来源"] in source_lines and list(entries(row, row["来源"])),
                    f"缺少术语表行号 {name}")
        if row["配套句对"]:
            matches += 1
            require(row["术语表记录"], f"配套句对缺少原表来源 {name}")
            for ref in split(row["配套句对"]):
                require(re.fullmatch(r"T[56]#[1-9]\d*", ref), f"配套句对格式异常 {name}")
                code, number = ref.split("#")
                require(int(number) <= {"T5": 626, "T6": 1746}[code], f"配套句对越界 {ref}")
        for code, numbers, en, zh, _ in entries(row):
            require(code in source_lines and en and zh, f"术语表字段不完整 {name}")
            require(i in lex.exact(en) and i in lex.exact(zh), f"原表词形漏检 {name}")
            for n in numbers:
                require(n not in source_lines[code], f"重复引用 {code}#{n}")
                source_lines[code].add(n)
                require(lex.exact(f"{code}#{n}") == [i], f"来源定位异常 {code}#{n}")
        for word in [name] + split(row["英文别名"]):
            key = tokens(word)
            require(key not in seen or seen[key] == name, f"同名冲突 {word} / {seen.get(key)}")
            seen[key] = name
            require(i in lex.exact(word), f"英文漏检 {word}")
        for word in choices(row):
            if word:
                require(i in lex.exact(word), f"中文漏检 {word}")
        refs = dict(item.split("=", 1) for item in split(row.get("分域依据", "")))
        require(set(refs) == set(fields(row)), f"分域依据与译名不一致 {name}")
        for domain, value in fields(row).items():
            require(value and label(row, domain) == value, f"分域失败 {name} {domain}")
        require(normal(name), f"无有效英文 {name}")
    for n in range(7):
        require("T" + str(n) in evidence, f"缺少记忆库 T{n}")
    for code, count, concepts in (("G5", 284, 239), ("G6", 195, 165)):
        require(source_lines[code] == set(range(1, count + 1)), f"{code} 行号覆盖不完整")
        subset = by_glossary(rows, code)
        require(len(subset) == concepts, f"{code} 主词条数量异常")
        index = Glossary(subset, code)
        for i, item in enumerate(subset):
            for _, numbers, en, zh, _ in entries(item, code):
                require(i in index.exact(en) and i in index.exact(zh), f"{code} 限表查询失败 {en}")
                for n in numbers:
                    require(index.exact(f"{code}#{n}") == [i], f"{code} 限表行号异常 {n}")
        require(not index.exact("G6#1" if code == "G5" else "G5#1"), "混入未选原表的行号")
    require(matches == 220, "配套句对覆盖数量异常")
    rendered = format_hit(next(lex.find("G5#75")), glossary="G5")
    require("原表 G5#75" in rendered and "配套句对 T5#501" in rendered, "原表或句对未显示")
    require(not lex.exact("G5#285") and not lex.exact("G6#196"), "空行或越界行号被收录")
    cases = [
        ("bolt", "探洞", "锚栓"), ("bolts", "螺栓", "螺栓"),
        ("tape", "测量", "皮尺"), ("tape", "探洞", "扁带"),
        ("nut", "螺栓", "螺母"), ("nut", "探洞", "岩塞"),
        ("AHD", None, "人工高位导向"), ("WLL", None, "最大工作载荷"),
        ("SWL", None, "安全工作载荷"), ("MBS", None, "最小破断强度"),
        ("PCDs", None, "进程捕获设备"), ("KARABINERS", None, "锁扣"),
        ("rebelays", None, "中间保护站"), ("traverse lines", None, "横移线"),
        ("梅隆锁", None, "梅陇锁"), ("double sheet bend", None, "双接绳结"),
        ("sheet bend", None, "接绳结"), ("rope adjustment devices", None, "绳索调节设备"),
        ("working line ascenders", None, "工作绳索上升器"),
        ("safety line adjustment device", None, "安全绳索调节设备"),
        ("working line descender", None, "工作绳索下降器"),
        ("G5#62", None, "试验安排"), ("lntroduction", None, "简介"),
        ("Deutsches Institut für Normung", None, "德国标准化学会"),
        ("Powered winche", None, "电动绞盘"), ("G6#192", None, "里德·索恩"),
        ("HMPE", None, "超高分子量聚乙烯"), ("LCP", None, "液晶高分子聚合物"),
        ("PBO", None, "聚对苯撑苯并双恶唑纤维"),
        ("rope access system", "标准", "绳索行进系统"),
        ("rope access systems", "绳索物理", "绳索接近系统"),
        ("rigging", "绳索物理", "索具作业"), ("rigging", "探洞", "布线"),
        ("ring loading", "绳索物理", "环形承重"),
        ("maillon", "绳索物理", "梅隆锁"), ("maillon", "探洞", "梅陇锁"),
    ]
    require(label(next(lex.find("bolt")), "探洞初版") == "螺栓", "探洞版次选择不符")
    for query, domain, expected in cases:
        top = next(lex.find(query, domain), None)
        require(top and label(top, domain) == expected, f"查询不符 {query} {domain}")
    sentences = [
        ("double sheet bend and sheet bend", ["双接绳结", "接绳结"]),
        ("WLL, bolt, PCD and WLL.", ["最大工作载荷", "螺栓", "进程捕获设备"]),
        ("minimum breaking strength (MBS)", ["最小破断强度"]),
        ("25 kN and 4 N", ["千牛", "牛顿"]),
        ("检查双接绳结和横移线", ["检查", "双接绳结", "横移线"]),
        ("unrelatedword", []),
        ("AZ Tri-Bridle, Reed Thorne", ["AZ三绑绳", "里德·索恩"]),
        ("working line ascender and working line descender", ["工作绳索上升器", "工作绳索下降器"]),
        ("hand-operated winch, powered winches", ["手动绞盘", "电动绞盘"]),
        ("Codes of Practice (COP)", ["行为准则"]),
    ]
    for query, expected in sentences:
        got = [r["中文"] for r in lex.find(query, scan_only=True)]
        require(got == expected, f"整句匹配不符 {query} {got}")
    data = stats(rows)
    require(data["术语表不同词对"] == 276 and data["术语表覆盖主词条"] == 240,
            "术语表去重数量异常")
    require(len({z for _, _, _, z, _ in entries(next(lex.find("HMPE")))}) == 2, "HMPE 异译丢失")
    require("试验安" not in choices(next(lex.find("test arrangement"))), "截断译名不可作为推荐词")
    print(f"通过 · {len(rows)} 个主词条，{data['英文别名']} 个英文别名，"
          f"{data['分域词条']} 个分域词条，{len(cases)} 组查词和 {len(sentences)} 组整句测试。"
          f"两份术语表共覆盖 {sum(map(len, source_lines.values()))} 行。")


if __name__ == "__main__":
    main()
