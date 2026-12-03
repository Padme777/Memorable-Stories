import subprocess, sys
import v60sync as T, v2, v4, v6vis, short2, nightlook
nightlook.apply([short2, v2, v4, v6vis])
import brand2 as B2
idx = {s[0]: i for i, s in enumerate(T.scenes)}
EV = T.EV
T.scenes[idx["ti"]][3] = B2.with_embers(v2.title2, [0.35], 14)
for n, t in (("sch", T.REV['school']), ("s09", T.S.P['s09_cut'] + 0.5), ("res", EV['res_crush']), ("les", EV['les_until'])):
    T.scenes[idx[n]][3] = B2.with_embers(T.scenes[idx[n]][3], [t], len(n) * 7)
import os; os.makedirs("v60_out", exist_ok=True)
T.build_audio()
from multiprocessing import Pool
with Pool(8) as p:
    for x in p.imap_unordered(T.render, [i for i, s in enumerate(T.scenes) if s[0] != "end"]): print("done", x, flush=True)
open("v60_times.txt", "w").write(f"{T.LAST_VOICE:.3f} {T.SCN['end'][1]:.3f} {T.SCN['rev'][1]:.3f} {57.87 - (T.SCN['res'][1] + EV['res_crush']):.3f}\n")
