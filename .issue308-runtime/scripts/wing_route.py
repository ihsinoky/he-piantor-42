#!/usr/bin/env python3
"""Wing redesign stage 2: DSN export -> freerouting -> SES import -> zone refill -> save.
Usage: wing_route.py <board.kicad_pcb> <workdir-name> [max_passes]
Freerouting runs as a subprocess between export and import (two pcbnew
processes: this script re-invokes itself with --import after routing)."""
import sys, os, subprocess, hashlib
import pcbnew

RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# NOTE: the native freerouting-cli 2.5.0 build is broken for real boards
# (GraalVM serialization-config missing board item classes -> worker thread
# dies, process hangs). Use the platform JAR under the worktree JRE instead.
JAVA = os.path.join(RT, "jre", "bin", "java")
FRJAR = os.path.join(RT, "freerouting.jar")
FR = [JAVA, "-jar", FRJAR]

board_path, wd_name = sys.argv[1], sys.argv[2]
passes = sys.argv[3] if len(sys.argv) > 3 else "100"
wd = os.path.join(RT, wd_name)
os.makedirs(wd, exist_ok=True)
dsn = os.path.join(wd, "wing.dsn")
ses = os.path.join(wd, "wing.ses")
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")

if "--import" not in sys.argv:
    pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
    open(os.path.join(wd, "pro_before.txt"), "w").write(pro_before)
    b = pcbnew.LoadBoard(board_path)
    ok = pcbnew.ExportSpecctraDSN(b, dsn)
    print("DSN export:", ok, dsn, os.path.getsize(dsn))
    r = subprocess.run(FR + ["-de", dsn, "-do", ses, "-mp", passes],
                       capture_output=True, text=True)
    tail = [l for l in r.stdout.splitlines() if "INFO" in l or "ERROR" in l or "score" in l.lower()]
    print("\n".join(tail[-12:]))
    if r.returncode != 0 or not os.path.exists(ses):
        print("FREEROUTING FAILED rc=", r.returncode)
        print(r.stdout[-2000:]); print(r.stderr[-1000:])
        sys.exit(1)
    print("SES:", os.path.getsize(ses))
    os.execv(sys.executable, [sys.executable, os.path.abspath(__file__),
                              board_path, wd_name, passes, "--import"])

# ---- import phase (fresh process) ----
b = pcbnew.LoadBoard(board_path)
ok = pcbnew.ImportSpecctraSES(b, ses)
print("SES import:", ok)
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
print("zones refilled:", len(b.Zones()))
pcbnew.SaveBoard(board_path, b)
pro_before = open(os.path.join(wd, "pro_before.txt")).read().strip()
after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
print("kicad_pro changed:", after != pro_before)
print("saved", board_path)
