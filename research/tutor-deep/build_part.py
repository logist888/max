def build_tree(domains):
    root = N("ROOT", None, 0, [("", 1, False, "#000", False, 0)], "#fff", "#fff"); root.kind = "root"; root.x = 0
    STAT = collections.Counter()
    for dm in domains:
        c = DOMC[dm]; dl = [l for l in L if l[1] == dm]
        dn = N(f"D:{dm}", root, 0, [(dm, 11, True, "#ffffffcc", True, 0), (DOMN[dm], 13, True, "#ffffff", False, 0), (f"{nk(sum(l[4] for l in dl))} строк", 10, False, "#ffffffcc", False, 0)], c[2], c[2], 1, False, 9); dn.kind = "dom"
        for b in dict.fromkeys(l[2] for l in dl):
            bl = [l for l in dl if l[2] == b]
            bn = N(f"B:{dm}:{b}", dn, 1, [(b, 10.5, True, c[2], True, 0, f"{nk(sum(l[4] for l in bl))} строк"), (BRN[b], 12, True, "#1c2b2f", False, 0)], c[0], c[1], 1.8, False, 8); bn.kind = "br"
            for (l, _d, _b, name, n, obj, defin, vals) in bl:
                ln = N(f"L:{l}", bn, 2, [(l, 10.5, True, c[2], True, 0, f"{nk(n)} строк"), (name, 12, True, "#1c2b2f", False, 0)], c[0], c[1], 1.8, False, 7, tip=l + " " + name + " · " + defin); ln.kind = "leaf"
                oo = N(f"O:{l}", ln, 3, [(obj, 11, True, c[2], False, 0)], c[0], c[1], 1.4, False, 6, tip=f"{obj}: вывод автора по формулировке листа"); oo.kind = "obj"
                tn = N(f"T:{l}", oo, 4, [(defin, 10.8, False, "#26363a", False, 0)], "#ffffff", c[1], 1.3, False, 5); tn.kind = "task"
                if l == "I2":
                    for (nm, r, ex) in CTXI:
                        N(f"M:{l}:{nm}", tn, 5, [(nm, 10.8, False, "#26363a", False, 0), (f"{nk(r)} строк ветки I" + (f" · пример: {ex}" if ex else ""), 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4).kind = "theme"
                    N(f"M:{l}:ex", tn, 5, [("контрольные строки корпуса", 10.8, True, "#26363a", False, 0), ("; ".join(f"{p} ({k})" for p, k in EX[l]), 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4).kind = "theme"
                elif l in EX:
                    for p, k in EX[l]:
                        N(f"M:{l}:{p}", tn, 5, [(p, 10.8, False, "#26363a", False, 0), (f"контрольная строка · {k}", 9.2, False, "#6a7a76", False, 0)], "#fffdf6", c[1], 1.1, False, 4).kind = "theme"
                else:
                    N(f"M:{l}:gap", tn, 5, [("пробел: тем и числа фраз по листу в PDF нет (нужна построчная таблица из архива)", 10, False, "#6a6a62", False, 0)], "#f4f4f2", "#b5b5ad", 1.1, True, 4).kind = "theme"
                if not vals:
                    nv = N(f"G:{l}:none", ln, 6, [("вне границ продукта: ценность не назначается" if dm in "GH" else "ценность не назначена", 10, False, "#6a6a62", False, 0)], "#f4f4f2", "#b5b5ad", 1.1, True, 7); nv.kind = "vd"; continue
                vdn = {}
                for v in vals:
                    g, vn_, res, fl = VAL[v]
                    k = VDC[VDIDX[g] % len(VDC)]
                    if g not in vdn:
                        vdn[g] = N(f"G:{l}:{g}", ln, 6, [(g, 9, True, "#ffffffcc", True, 0), (VG[g], 10.8, True, "#ffffff", False, 0)], k, k, 1, False, 7); vdn[g].kind = "vd"
                    vn = N(f"V:{l}:{v}", vdn[g], 7, [(v, 9.5, True, k, True, 0), (vn_, 11.2, True, "#16313a", False, 0)], "#ffffff", k, 1.8, False, 7); vn.kind = "v"
                    N(f"RS:{l}:{v}", vn, 8, [(res, 10.5, False, "#33423e", False, 0)], "#fbfaf6", k, 1.2, False, 6).kind = "rs"
                    groups = collections.OrderedDict()
                    for f in fl: groups.setdefault(F[f]["service"], []).append(f)
                    for s, fs_ in groups.items():
                        sn = N(f"S:{l}:{v}:{s}", vn, 9, [(s, 9, True, "#c5cdea", True, 0), (SV[s]["name"], 11, True, "#ffffff", False, 0)], "#27345a", "#27345a", 1, False, 6, tip=s + " " + SV[s]["name"]); sn.kind = "sv"
                        for f in fs_:
                            prop = not F[f]["status"].startswith("Работает")
                            fn = N(f"F:{l}:{v}:{f}", sn, 10, [(F[f]["name"], 10.6, False, "#2b3b3f", False, 44)], "#fff6ee" if prop else "#f4f6fb", "#e0894a" if prop else "#9aa6c4", 1.1, prop, 4, tip=f + " " + F[f]["name"] + " · " + F[f]["status"]); fn.kind = "f"; fn.code = f; STAT["функций показано"] += 1
                            if prop: STAT["из них предложено"] += 1
                        for t in SVTX.get(s, [])[:2]:
                            k2 = TXC[TX[t]["cls"]]; pay = TX[t]["payee"] if TX[t]["payee"] != "—" else "без оплаты"
                            tn2 = N(f"X:{l}:{v}:{s}:{t}", sn, 11, [(TX[t]["name"], 10.6, False, "#26363a", False, 34)], k2[0], k2[1], 1.2, False, 5, tip=f"{t} {TX[t]['name']} · {TX[t]['cls_name']} · {pay}"); tn2.kind = "tx"; tn2.code = t; STAT["транзакций показано"] += 1
                    STAT["ценностных вхождений"] += 1
                STAT["листьев с ценностью"] += 1
            STAT["листьев"] += len(bl)
    return root, STAT
