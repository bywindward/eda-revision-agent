#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EDA Revision verifier CLI (zero third-party deps, Python 3.9+).

Subcommands:
  netlist-diff SCH.protel PCB.protel [--json OUT.json] [--md OUT.md]
      Parse two Protel2 netlists (schematic vs PCB) and compare nets / pins / components.
      Exit 0 = identical; exit 1 = differences found; exit 2 = usage/parse error.

  drc-report DRC.json [--json OUT.json] [--md OUT.md]
      Normalize EDA verification JSON shapes (drc_final.json, drc_summary.json,
      final_verify_raw.json with {ok,value:"<json string>"}) into a readable DRC report.
      Exit 0 = DRC total == 0; exit 1 = violations; exit 2 = usage/parse error.

Examples:
  python tools/verify_revision.py netlist-diff cases/case3_verify_cli/inputs/case2_sch.protel.txt \\
      cases/case3_verify_cli/inputs/case2_pcb.protel.txt --md report.md
  python tools/verify_revision.py drc-report cases/case2_gnss_v69_relayout/evidence/drc_final.json
"""
import argparse
import json
import os
import re
import sys


# ---------------------------------------------------------------- Protel2 netlist
PIN_RE = re.compile(r"^.+-\d+$")


def parse_protel(text):
    """Return (comps, nets) from a Protel2 netlist.

    comps: {ref: {"footprint": str, "parttype": str}}
    nets:  {net_name: set("REF-PIN", ...)}
    """
    lines = [ln.rstrip("\r\n").strip() for ln in text.replace("\r\n", "\n").split("\n")]
    comps, nets = {}, {}
    n = len(lines)
    i = 0
    while i < n:
        s = lines[i]
        if s == "[":
            # component block until "]"
            block = []
            i += 1
            while i < n and lines[i] != "]":
                if lines[i]:
                    block.append(lines[i])
                i += 1
            ref = fp = pt = ""
            k = 0
            while k < len(block) - 1:
                if block[k] == "DESIGNATOR" and not ref:
                    ref = block[k + 1]
                elif block[k] == "FOOTPRINT" and not fp:
                    fp = block[k + 1]
                elif block[k] == "PARTTYPE" and not pt:
                    pt = block[k + 1]
                k += 1
            if ref:
                comps[ref] = {"footprint": fp, "parttype": pt}
        elif s == "(":
            # net block until ")"
            i += 1
            items = []
            while i < n and lines[i] != ")":
                if lines[i]:
                    items.append(lines[i])
                i += 1
            if items:
                name = items[0].strip().strip('"')
                pins = set()
                for it in items[1:]:
                    tok = it.split()[0].strip('"')
                    if PIN_RE.match(tok):
                        pins.add(tok)
                if name:
                    nets[name] = pins
        i += 1
    return comps, nets


def compare_netlists(sch_text, pcb_text):
    sc, sn = parse_protel(sch_text)
    pc, pn = parse_protel(pcb_text)
    only_sch_nets = sorted(set(sn) - set(pn))
    only_pcb_nets = sorted(set(pn) - set(sn))
    net_pin_diffs = []
    for net in sorted(set(sn) & set(pn)):
        if sn[net] != pn[net]:
            net_pin_diffs.append({
                "net": net,
                "only_sch": sorted(sn[net] - pn[net]),
                "only_pcb": sorted(pn[net] - sn[net]),
            })
    sch_all = set().union(*sn.values()) if sn else set()
    pcb_all = set().union(*pn.values()) if pn else set()
    only_sch_pins = sorted(sch_all - pcb_all)
    only_pcb_pins = sorted(pcb_all - sch_all)
    same = (not only_sch_nets and not only_pcb_nets and not net_pin_diffs
            and set(sc) == set(pc) and sch_all == pcb_all)
    return {
        "same": same,
        "sch_nets": len(sn),
        "pcb_nets": len(pn),
        "sch_comps": len(sc),
        "pcb_comps": len(pc),
        "sch_total_pins": len(sch_all),
        "pcb_total_pins": len(pcb_all),
        "only_sch_nets": only_sch_nets,
        "only_pcb_nets": only_pcb_nets,
        "only_sch_comps": sorted(set(sc) - set(pc)),
        "only_pcb_comps": sorted(set(pc) - set(sc)),
        "only_sch_pins": only_sch_pins,
        "only_pcb_pins": only_pcb_pins,
        "net_pin_diffs": net_pin_diffs,
    }


def render_netlist_md(res, sch_path, pcb_path):
    out = [
        "# Netlist Diff Report (Protel2)",
        "",
        "- Schematic netlist: `%s`" % sch_path,
        "- PCB netlist: `%s`" % pcb_path,
        "- Result: **%s**" % ("PASS — nets/pins/components identical" if res["same"] else "FAIL — differences found"),
        "- Nets: sch %d / pcb %d ; Components: sch %d / pcb %d ; Pins: sch %d / pcb %d"
        % (res["sch_nets"], res["pcb_nets"], res["sch_comps"], res["pcb_comps"],
           res["sch_total_pins"], res["pcb_total_pins"]),
        "",
    ]
    if res["same"]:
        out.append("No differences in net names, component sets, or per-net pin membership.")
    else:
        for key, label in (("only_sch_nets", "Nets only in schematic"), ("only_pcb_nets", "Nets only in PCB"),
                           ("only_sch_comps", "Components only in schematic"), ("only_pcb_comps", "Components only in PCB"),
                           ("only_sch_pins", "Pins only in schematic"), ("only_pcb_pins", "Pins only in PCB")):
            if res[key]:
                out.append("- %s (%d): %s" % (label, len(res[key]), ", ".join(res[key][:30])))
        if res["net_pin_diffs"]:
            out += ["", "## Per-net pin differences", "", "| Net | Only in schematic | Only in PCB |", "|---|---|---|"]
            for d in res["net_pin_diffs"]:
                out.append("| %s | %s | %s |" % (d["net"], ", ".join(d["only_sch"]) or "-", ", ".join(d["only_pcb"]) or "-"))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- DRC JSON normalize
def load_drc_payload(path):
    """Accept several real EDA verification JSON shapes and normalize."""
    raw = open(path, "r", encoding="utf-8").read()
    obj = json.loads(raw)
    # unwrap {ok, value: "<json string>" | {...}}
    while isinstance(obj, dict) and "value" in obj and ("ok" in obj or len(obj) <= 4):
        v = obj["value"]
        if isinstance(v, str):
            obj = json.loads(v)
        elif isinstance(v, dict):
            obj = v
        else:
            break
    if not isinstance(obj, dict):
        raise ValueError("unsupported DRC JSON root type: %s" % type(obj).__name__)
    # unwrap extra {result: {...}} wrapper if present
    if "drc" not in obj and "drc_total" not in obj and isinstance(obj.get("result"), dict):
        obj = obj["result"]
    drc = obj.get("drc") if isinstance(obj.get("drc"), dict) else None
    if drc is not None:
        total = int(drc.get("total", 0))
        by = drc.get("by") or {}
    else:
        total = int(obj.get("drc_total", 0))
        by = obj.get("drc_by") or {}
    stats = {
        "rule": obj.get("rule") or obj.get("ruleName") or "",
        "comps": obj.get("comps", obj.get("components")),
        "pads": obj.get("pads"),
        "lines": obj.get("lines", obj.get("tracks")),
        "vias": obj.get("vias"),
        "pours": obj.get("pours"),
    }
    return {
        "source": path,
        "rule": stats["rule"],
        "comps": stats["comps"],
        "pads": stats["pads"],
        "lines": stats["lines"],
        "vias": stats["vias"],
        "pours": stats["pours"],
        "drc_total": total,
        "drc_by": by if isinstance(by, dict) else dict(by),
        "passed": total == 0,
    }


def render_drc_md(rep):
    out = [
        "# DRC Report",
        "",
        "- Source: `%s`" % rep["source"],
        "- Result: **%s** (total violations = %d)" % ("PASS" if rep["passed"] else "FAIL", rep["drc_total"]),
        "- Rule: %s" % (rep["rule"] or "(not recorded)"),
        "",
        "| Metric | Value |",
        "|---|---|",
        "| Components | %s |" % rep["comps"],
        "| Pads | %s |" % rep["pads"],
        "| Lines | %s |" % rep["lines"],
        "| Vias | %s |" % rep["vias"],
        "| Pours | %s |" % rep["pours"],
        "| DRC total | %d |" % rep["drc_total"],
    ]
    if rep["drc_by"]:
        out += ["", "## Violations by category", "", "| Category | Count |", "|---|---|"]
        for k, v in rep["drc_by"].items():
            out.append("| %s | %s |" % (k, v))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- CLI
def write_text(path, text):
    d = os.path.dirname(os.path.abspath(path))
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def cmd_netlist_diff(args):
    sch = open(args.sch, "r", encoding="utf-8", errors="replace").read()
    pcb = open(args.pcb, "r", encoding="utf-8", errors="replace").read()
    res = compare_netlists(sch, pcb)
    if args.json:
        write_text(args.json, json.dumps(res, ensure_ascii=False, indent=2) + "\n")
    md = render_netlist_md(res, args.sch, args.pcb)
    if args.md:
        write_text(args.md, md)
    if not args.json and not args.md:
        print(md)
    else:
        print("netlist-diff: %s (nets sch=%d pcb=%d, pins sch=%d pcb=%d, diffs=%d)"
              % ("PASS" if res["same"] else "FAIL", res["sch_nets"], res["pcb_nets"],
                 res["sch_total_pins"], res["pcb_total_pins"], len(res["net_pin_diffs"])))
    return 0 if res["same"] else 1


def cmd_drc_report(args):
    rep = load_drc_payload(args.drc)
    if args.json:
        write_text(args.json, json.dumps(rep, ensure_ascii=False, indent=2) + "\n")
    md = render_drc_md(rep)
    if args.md:
        write_text(args.md, md)
    if not args.json and not args.md:
        print(md)
    else:
        print("drc-report: %s (total=%d, comps=%s pads=%s lines=%s vias=%s pours=%s)"
              % ("PASS" if rep["passed"] else "FAIL", rep["drc_total"], rep["comps"],
                 rep["pads"], rep["lines"], rep["vias"], rep["pours"]))
    return 0 if rep["passed"] else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="EDA Revision verifier CLI (netlist diff + DRC report)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("netlist-diff", help="compare schematic vs PCB Protel2 netlists pin-by-pin")
    p1.add_argument("sch", help="schematic Protel2 netlist file")
    p1.add_argument("pcb", help="PCB Protel2 netlist file")
    p1.add_argument("--json", help="write JSON result to this path")
    p1.add_argument("--md", help="write Markdown report to this path")
    p1.set_defaults(func=cmd_netlist_diff)

    p2 = sub.add_parser("drc-report", help="normalize EDA DRC/verify JSON into report")
    p2.add_argument("drc", help="JSON from pcb_Drc.checkDetailed()/final verify")
    p2.add_argument("--json", help="write normalized JSON to this path")
    p2.add_argument("--md", help="write Markdown report to this path")
    p2.set_defaults(func=cmd_drc_report)

    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except Exception as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
