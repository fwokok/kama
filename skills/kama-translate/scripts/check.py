"""离线检查 kama翻译 的词表、查询、分域选择和复合词匹配。"""
import sys

sys.dont_write_bytecode = True
from lookup import Glossary, choices, fields, label, normal, split, stats, terms, tokens


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    rows = terms()
    lex = Glossary(rows)
    seen = {}
    evidence = set()
    for i, row in enumerate(rows):
        name = row["英文"]
        require(name and row["中文"] and row["来源"] and row["译名依据"], f"词条不完整 {i+2}")
        evidence.add(row["来源"])
        if row["来源"].startswith("T"):
            require(row["清洗后句对序号"].isdigit() and row["记忆库译形"], f"缺少记忆库定位 {name}")
            total = sum(int(x.split("=")[1]) for x in row["来源分布"].split())
            require(total == int(row["同段共现数"]), f"共现数不同 {name}")
        else:
            require(row["英文PDF页"] and row["中文PDF页或段"], f"缺少书稿定位 {name}")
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
    ]
    require(label(next(lex.find("bolt")), "探洞初版") == "螺栓", "探洞版次选择不符")
    for query, domain, expected in cases:
        top = next(lex.find(query, domain), None)
        require(top and label(top, domain) == expected, f"查询不符 {query} {domain}")
    for query, expected in [
        ("double sheet bend and sheet bend", ["双接绳结", "接绳结"]),
        ("WLL, bolt, PCD and WLL.", ["最大工作载荷", "螺栓", "进程捕获设备"]),
        ("minimum breaking strength (MBS)", ["最小破断强度"]),
        ("25 kN and 4 N", ["千牛", "牛顿"]),
        ("检查双接绳结和横移线", ["检查", "双接绳结", "横移线"]),
        ("unrelatedword", []),
    ]:
        got = [r["中文"] for r in lex.find(query, scan_only=True)]
        require(got == expected, f"整句匹配不符 {query} {got}")
    data = stats(rows)
    print(f"通过 · {len(rows)} 个主词条，{data['英文别名']} 个英文别名，"
          f"{data['分域词条']} 个分域词条，{len(cases)} 组查词和 6 组整句测试。")


if __name__ == "__main__":
    main()
