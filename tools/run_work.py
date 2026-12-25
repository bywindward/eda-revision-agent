"""Run a JS file against a headless LCEDA session for the given project dir."""
import subprocess, sys, os, json, re, time

EXE = r"C:\Users\Administrator\AppData\Local\Programs\lceda-pro\lceda-pro.exe"


def cli(*args, timeout=240):
    p = subprocess.run([EXE, *args], capture_output=True, timeout=timeout,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    return p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def find_eprj(d):
    for f in os.listdir(d):
        if f.endswith(".eprj3"):
            return os.path.join(d, f)
    return None


def main():
    proj_dir, js_file = sys.argv[1], sys.argv[2]
    out_file = sys.argv[3] if len(sys.argv) > 3 else None
    ep = find_eprj(proj_dir)
    o, e = cli("open", "--headless", "true", "--path", ep, timeout=180)
    m = re.search(r'"sessionId"\s*:\s*"([^"]+)"', o)
    if not m:
        print("OPEN_FAIL", o[:800], e[:400])
        sys.exit(2)
    sid = m.group(1)
    try:
        for attempt in range(6):
            o, e = cli("invoke", "--session", sid, "--code-file", js_file, "--timeout", "600000", timeout=660)
            if "not ready" in o.lower() or "no such" in o.lower():
                time.sleep(3)
                continue
            break
        if out_file:
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(o)
            print("WROTE", out_file, len(o))
            print(o[:400])
        else:
            sys.stdout.buffer.write(o.encode("utf-8"))
    finally:
        cli("session", "close", "--session", sid, "--destroy", "true", timeout=60)


if __name__ == "__main__":
    main()
