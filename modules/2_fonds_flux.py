# Fonds avec flux (TWR, Dietz, TRI) — module independant
# Extrait de analyse_perf.py (Master 222, Dauphine).
# Script autonome : aucune importation d'un autre module,
# les fonctions utilitaires sont incluses dans ce fichier.
# MicroPython (NumWorks) : aucune entree vide, on tape
# toujours un nombre ; les series demandent d'abord
# leur nombre d'elements. Injection : my.numworks.com/python.

import math

def pnum(s):
  s = s.strip().replace(",", ".")
  if "/" in s:
    a = s.split("/")
    return float(a[0]) / float(a[1])
  return float(s)

def gf(msg):
  # Un nombre est toujours exige : sur NumWorks, EXE vide ne marche pas.
  while True:
    try:
      s = input(msg + ": ").strip()
    except EOFError:
      raise SystemExit(0)
    try:
      return pnum(s)
    except Exception:
      print("Erreur : entrez un nombre.")

def gp(msg):
  return gf(msg + " (%)") / 100.0

def gi(msg):
  return int(round(gf(msg)))

def gdef(msg, d):
  # Valeur par defaut explicite : 1=garder, 0=saisir.
  print(msg + " [defaut " + str(d) + "]")
  if gi("1=garder, 0=saisir") == 1:
    return pnum(str(d))
  return gf(msg)

def gpdef(msg, d):
  return gdef(msg + " (%)", d) / 100.0

def gfo(msg):
  # Valeur optionnelle : 1=connue, 0=absente.
  if gi(msg + " ? 1=oui, 0=non") == 1:
    return gf(msg)
  return None

def gpo(msg):
  v = gfo(msg + " (%)")
  return None if v is None else v / 100.0

def gnom(msg):
  # Nom non vide (EXE vide ne marche pas sur NumWorks).
  while True:
    s = input(msg + ": ").strip()
    if s != "":
      return s
    print("Nom obligatoire.")

def pause():
  # Sur NumWorks, il faut taper quelque chose : 1 puis EXE.
  try:
    input("1 puis EXE pour continuer : ")
  except EOFError:
    pass

def fp(x, d=2):
  return ("{:." + str(d) + "f}%").format(x * 100.0)

def fn(x, d=4):
  return ("{:." + str(d) + "f}").format(x)

def pad(s, w):
  # MicroPython n'a pas str.ljust : on complete a la main.
  s = str(s)
  while len(s) < w:
    s = s + " "
  return s

def tbl(hdr, rows):
  w = [max(len(str(h)), max([len(str(r[i])) for r in rows] + [0])) for i, h in enumerate(hdr)]
  ln = " ".join([pad(h, w[i]) for i, h in enumerate(hdr)])
  print(ln)
  print("-" * min(len(ln), 40))
  for r in rows:
    print(" ".join([pad(r[i], w[i]) for i, h in enumerate(hdr)]))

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
  conv = gi("Convention (1 ou 2)")
  print("\nSaisissez V0, F0, V1, F1...")
  print("(Flux >0 entree, <0 sortie, 0=aucun)")
  nd = gi("Nombre de dates")
  vs, fs = [], []
  for i in range(nd):
    vs.append(gf("Date t" + str(i) + " - Valeur V" + str(i)))
    fs.append(gf("Date t" + str(i) + " - Flux F" + str(i) + " (0 si aucun)"))
  if len(vs) < 2:
    return
  vl0 = gdef("VL de depart VL0", 100)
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
    print("Entrez le poids temps (ex: 31/92).")
    if gi("Calculer MDR/TRI ? 1=oui, 0=non") == 1:
      ws = []
      for k in range(len(nz)):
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
  if gi("1=oui, 0=non") == 1:
    f_ann = gp("Frais f")
    y = gf("Duree en annees (ex: 3/12)")
    rb = (1 + twr_tot) / ((1 - f_ann) ** y) - 1
    rn = (1 + twr_tot) * ((1 - f_ann) ** y) - 1
    print("Si TWR net -> Brut =", fp(rb, 3))
    print("Si TWR brut -> Net =", fp(rn, 3))

def main():
  while True:
    evaluer_fonds_et_flux()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
