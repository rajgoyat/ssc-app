"""
Vocab Alert - undo upload by category
- Sirf us category wale NAYE words delete (jinki cats = sirf wahi category)
- Purane words (Normal + wo category) se sirf wo category hatti hai
Server band karke chalao. Folder: jahan vocab.json aur idioms.json hain.
"""
import json, os, shutil, sys

FILES = ["vocab.json", "idioms.json"]


def cats_of(w):
    c = w.get("cats")
    if isinstance(c, str):
        c = [x.strip() for x in c.split(",")]
    return [str(x).strip() for x in (c or []) if str(x).strip()]


def walk(obj, cat, stats, apply):
    """Recursively find lists of word dicts (items having 'en')."""
    if isinstance(obj, list):
        if obj and all(isinstance(i, dict) and "en" in i for i in obj):
            out = []
            for w in obj:
                cs = cats_of(w)
                low = [c.lower() for c in cs]
                if cat in low:
                    rest = [c for c in cs if c.lower() != cat]
                    if not rest or [c.lower() for c in rest] == ["normal"]:
                        stats["deleted"].append(w.get("en", ""))
                        continue            # naya word: hata do
                    stats["stripped"] += 1
                    if apply:
                        w["cats"] = rest
                out.append(w)
            if apply:
                obj[:] = out
        else:
            for i in obj:
                walk(i, cat, stats, apply)
    elif isinstance(obj, dict):
        for v in obj.values():
            walk(v, cat, stats, apply)


def main():
    present = [f for f in FILES if os.path.exists(f)]
    if not present:
        print("vocab.json / idioms.json nahi mili. Script ko English folder me chalao.")
        sys.exit(1)

    cat = input("Category ka naam (jaise Preposition): ").strip().lower()
    if not cat:
        print("Naam khali hai.")
        sys.exit(1)

    data, total_del, total_strip = {}, [], 0
    for f in present:
        with open(f, "r", encoding="utf-8") as fh:
            data[f] = json.load(fh)
        stats = {"deleted": [], "stripped": 0}
        walk(data[f], cat, stats, apply=False)
        total_del += stats["deleted"]
        total_strip += stats["stripped"]
        print("%s: %d word delete honge, %d se category hategi" % (f, len(stats["deleted"]), stats["stripped"]))

    if not total_del and not total_strip:
        print("Is category ka koi word nahi mila.")
        return
    if total_del:
        print("Delete hone wale words:", ", ".join(total_del[:30]) + (" ..." if len(total_del) > 30 else ""))

    if input("Aage badhna hai? (y/n): ").strip().lower() != "y":
        print("Cancel.")
        return

    for f in present:
        shutil.copyfile(f, f + ".bak")
        stats = {"deleted": [], "stripped": 0}
        walk(data[f], cat, stats, apply=True)
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(data[f], fh, ensure_ascii=False, indent=2)
    print("Done. Backup .bak files me hai. Ab server chalao aur Ctrl+F5 dabao.")


main()
