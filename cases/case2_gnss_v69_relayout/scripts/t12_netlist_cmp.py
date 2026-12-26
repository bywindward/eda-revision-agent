# -*- coding: utf-8 -*-
"""T12 网表逐脚核对：Protel2 (sch vs pcb) 逐网逐脚比对"""
import json, sys, re, os
W = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
o = json.loads(open(W + r"\t12_netlist_dump.json", encoding="utf-8").read())
d = json.loads(o["value"])

def parse(s):
    s = s.replace("\r\n", "\n")
    L = s.split("\n")
    nets = {}
    i = 0
    while i < len(L):
        if L[i].strip() == "(":
            j = i + 1
            name = L[j].strip(); j += 1
            pins = set(); pinfo = {}
            while j < len(L) and L[j].strip() != ")":
                t = L[j].strip().split()
                if t:
                    p = t[0]
                    m = re.match(r"^(.+)-(\d+)$", p)
                    if m:
                        pins.add(p)
                        pinfo[p] = t[1] if len(t) > 1 else ""
                j += 1
            nets[name] = pins
            i = j + 1
        else:
            i += 1
    comps = set()
    i = 0
    while i < len(L):
        if L[i].strip() == "[":
            for k in range(i + 1, min(i + 6, len(L))):
                if L[k].strip() == "DESIGNATOR":
                    comps.add(L[k + 1].strip()); break
        i += 1
    return nets, comps

pn, pc = parse(d["pcb"]); sn, sc = parse(d["sch"])
res = {"pcb_nets": len(pn), "sch_nets": len(sn), "pcb_comps": len(pc), "sch_comps": len(sc)}
res["only_pcb_nets"] = sorted(set(pn) - set(sn)); res["only_sch_nets"] = sorted(set(sn) - set(pn))
res["only_pcb_comps"] = sorted(pc - sc); res["only_sch_comps"] = sorted(sc - pc)
diff = []
for n in sorted(set(pn) & set(sn)):
    if pn[n] != sn[n]:
        diff.append({"net": n, "only_pcb": sorted(pn[n] - sn[n]), "only_sch": sorted(sn[n] - pn[n])})
res["net_pin_diffs"] = diff
allp = set().union(*pn.values()) if pn else set(); alls = set().union(*sn.values()) if sn else set()
res["total_pins_pcb"] = len(allp); res["total_pins_sch"] = len(alls)
res["same"] = (not res["only_pcb_nets"] and not res["only_sch_nets"] and not res["only_pcb_comps"] and not res["only_sch_comps"] and not diff and allp == alls)
json.dump(res, open(W + r"\t12_netlist_compare.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "net_pin_diffs"}, ensure_ascii=False))
print("net_pin_diffs:", len(diff))
for x in diff[:10]: print("  ", x)
