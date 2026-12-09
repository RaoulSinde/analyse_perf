# Fonds avec flux (TWR, Dietz, TRI) — module independant
# Extrait de analyse_perf.py (Master 222, Dauphine).
# Script autonome : aucune importation d'un autre module,
# les fonctions utilitaires sont incluses dans ce fichier.
# Injection NumWorks : my.numworks.com/python, glisser ce fichier.

import math

def pnum(s):
  s = s.strip().replace(",", ".")
  if "/" in s:
    a = s.split("/")
    return float(a[0]) / float(a[1])
  return float(s)

def gf(msg, d=None):
  p = msg + (" [{}]: ".format(d) if d is not None else ": ")
  while True:
    try:
      s = input(p).strip()
    except EOFError:
      raise SystemExit(0)
    try:
      if s == "" and d is not None:
        return pnum(str(d))
      return pnum(s)
    except Exception:
      print("Erreur : entrez un nombre valide.")

def gf_opt(msg):
  while True:
    try:
      s = input(msg + ": ").strip()
    except EOFError:
      return None
    try:
      if s == "":
        return None
      return pnum(s)
    except Exception:
      print("Erreur : entrez un nombre valide.")

def gp(msg, d=None):
  return gf(msg + " (%)", d) / 100.0

def gp_opt(msg):
  v = gf_opt(msg + " (%)")
  return None if v is None else v / 100.0

def gi(msg, d=None):
  return int(round(gf(msg, d)))

def pause():
  try:
    input("[EXE] pour voir la suite...")
  except EOFError:
    pass

def fp(x, d=2):
  return ("{:." + str(d) + "f}%").format(x * 100.0)

def fn(x, d=4):
  return ("{:." + str(d) + "f}").format(x)

def tbl(hdr, rows):
  w = [max(len(str(h)), max([len(str(r[i])) for r in rows] + [0])) for i, h in enumerate(hdr)]
  ln = " ".join([str(h).ljust(w[i]) for i, h in enumerate(hdr)])
  print(ln)
  print("-" * min(len(ln), 40))
  for r in rows:
    print(" ".join([str(r[i]).ljust(w[i]) for i, h in enumerate(hdr)]))

def cum(lst):
  c = 1.0
  for x in lst:
    c *= (1.0 + x)
  return c - 1.0

# 2. FONDS AVEC FLUX : TWR, VL, DIETZ, TRI
def solve_tri(v0, vt, fs, ws):
  def f(r):
    s = v0 * (1.0 + r) - vt
    for fl, w in zip(fs, ws):
      s += fl * ((1.0 + r) ** w)
    return s
  lo, hi = -0.9999, 10.0
  flo = f(lo)
  for _ in range(100):
    m = 0.5 * (lo + hi)
    fm = f(m)
    if abs(fm) < 1e-10:
      return m
    if (flo > 0 and fm > 0) or (flo < 0 and fm < 0):
      lo, flo = m, fm
    else:
      hi = m
  return 0.5 * (lo + hi)

def evaluer_fonds_et_flux():
  print("\n--- TWR, PARTS/VL, DIETZ & TRI ---")
  print("Les valeurs Vt sont-elles AVANT")
  print("le flux externe du jour ?")
  print("1. Oui : Vt avant flux (cas du")
  print("   tableau : V 30/11 = 1 200 000")
  print("   avant l'apport de 1 000 000)")
  print("2. Non : Vt apres flux du jour")
  conv = gi("Convention", 1)
  print("\nSaisissez V0, F0, V1, F1...")
  print("(Flux >0 entree, <0 sortie, 0=aucun)")
  print("Laissez V vide + EXE apres la fin.")
  vs, fs = [], []
  while True:
    i = len(vs)
    v = gf_opt("Date t" + str(i) + " - Valeur V" + str(i))
    if v is None:
      break
    f = gf("Date t" + str(i) + " - Flux F" + str(i), 0)
    vs.append(v); fs.append(f)
  if len(vs) < 2:
    return
  vl0 = gf("VL de depart VL0", 100)
  vc = [vs[i] - fs[i] if conv == 2 else vs[i] for i in range(len(vs))]
  nt = vc[0] / vl0
  vlt = vl0
  cm = 1.0
  rows = [["t0", "-", fn(nt, 1), fn(vlt, 2)]]
  for i in range(1, len(vs)):
    if conv == 1:
      r = vs[i] / (vs[i-1] + fs[i-1]) - 1.0
    else:
      r = (vs[i] - fs[i]) / vs[i-1] - 1.0
    cm *= (1.0 + r)
    nt = nt + fs[i-1] / vlt
    vlt = vc[i] / nt
    rows.append(["t"+str(i), fp(r), fn(nt, 1), fn(vlt, 2)])
  twr_tot = cm - 1.0
  print("\nTableau TWR, Parts et VL :")
  tbl(["t", "TWR", "Parts", "VL"], rows)
  print("TWR cumule total =", fp(twr_tot, 3))
  print("Arrondi QCM : TWR =", fp(round(twr_tot, 4), 2))

  nz = [(i, fs[i]) for i in range(len(fs)) if fs[i] != 0]
  sf = sum([x[1] for x in nz])
  pnl = vc[-1] - (vc[0] + sf)
  sdr = pnl / (vc[0] + 0.5 * sf)
  print("\nResultats Money-Weighted (MWR) :")
  print("Gain/Perte (P&L)   =", fn(pnl, 2))
  print("Dietz simple (SDR) =", fp(sdr, 3))

  if nz:
    print("\nPour Dietz modifie (MDR) et TRI :")
    print("Entrez le poids temps (ex: 31/92)")
    print("ou laissez vide + EXE pour passer.")
    w0 = gf_opt("Poids temps flux 1")
    if w0 is not None:
      ws = [w0]
      for k in range(1, len(nz)):
        ws.append(gf("Poids temps flux " + str(k+1)))
      fls = [x[1] for x in nz]
      mdr = pnl / (vc[0] + sum([fls[k]*ws[k] for k in range(len(fls))]))
      tri = solve_tri(vc[0], vc[-1], fls, ws)
      print("Dietz modifie (MDR)=", fp(mdr, 3))
      print("TRI sur la periode =", fp(tri, 3))
      print("Arrondi QCM : SDR =", fp(round(sdr, 4), 2),
            "| MDR =", fp(round(mdr, 4), 2))
      if tri < twr_tot:
        print("TRI < TWR : l'apport a precede une baisse.")
      elif tri > twr_tot:
        print("TRI > TWR : l'apport a precede une hausse.")
      else:
        print("TRI = TWR : pas d'effet de timing des flux.")

  print("\nAjuster le TWR pour frais annuels ?")
  f_ann = gp_opt("Frais f (EXE vide=passer)")
  if f_ann is not None:
    y = gf("Duree en annees (ex: 3/12)")
    rb = (1 + twr_tot) / ((1 - f_ann) ** y) - 1
    rn = (1 + twr_tot) * ((1 - f_ann) ** y) - 1
    print("Si TWR net -> Brut =", fp(rb, 3))
    print("Si TWR brut -> Net =", fp(rn, 3))

def main():
  while True:
    evaluer_fonds_et_flux()
    if gi("Nouveau calcul ? 1=oui, 0=quitter", 0) == 0:
      break

main()
