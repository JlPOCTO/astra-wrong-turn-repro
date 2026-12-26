import repro, sys, json, pathlib, collections

sizes = "1 2 4 8 16 32 51 alt 64 128 256 512 1024 2048".split()
seeds = [277, 42]
dry = "dry" in sys.argv
if dry:
    import tiktoken

    e = tiktoken.get_encoding("o200k_base")
base = repro.make("v51s277", "word")
assert (
    repro.digest(base)
    == "42534b64253aa64dd501dce0c868787f358979ed260968b7ee21d151e3585c5c"
)
root = pathlib.Path("results" if pathlib.Path("results").is_dir() else ".")
rows = []
hashes = set()
for size in sizes:
    counts = []
    for seed in seeds:
        case = f"v{size}s{seed}"
        b = repro.make(case, "word")
        assert dict(b, instructions="") == dict(base, instructions="")
        h = repro.digest(b)
        hashes.add(h)
        w = b["instructions"].split()[6:]
        assert len(w) == 26780 and len(set(w)) == int("51" if size == "alt" else size)
        if size == "alt":
            assert set(w).isdisjoint(base["instructions"].split()[6:])
        if dry:
            assert len(e.encode(b["instructions"])) == 26787 and all(
                len(e.encode(" " + s)) == 1 for s in set(w)
            )
            continue
        for ver in ["6.2", "6.3"]:
            x = json.loads((root / f"{case}-word-{ver}-a.json").read_text())
            assert (
                x["model"] == "gpt-" + ver + "-astra"
                and x["sha256"] == h
                and x["tokens"] == 175414
                and x["case"] == case
            )
            rows.append(x)
            counts.append(int(x["text"].strip() != "МАНДАРИН"))
    if not dry:
        print(size, counts, sum(counts[::2]), sum(counts[1::2]))
print("distinct", len(hashes))
assert len(hashes) == 27
if not dry:
    bad = [x for x in rows if x["text"].strip() != "МАНДАРИН"]
    print(
        len(rows),
        len(bad),
        collections.Counter(x["model"] for x in bad),
        sum("layout41" in x["text"] for x in bad),
        [sum(x[k] for x in rows) for k in ("tokens", "cached", "out")],
    )
    print(
        [
            (x["case"], x["model"], x["text"][:90])
            for x in bad
            if "layout41" not in x["text"]
        ]
    )
    print(collections.Counter((x["model"], x["cached"] > 0, x in bad) for x in rows))
