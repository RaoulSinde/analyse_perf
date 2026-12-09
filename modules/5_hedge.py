# Performance hedgee (forward, taux, XCB) — module independant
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

# 5. COUVERTURE DE CHANGE (HEDGE)
def calculer_hedge_change():
  print("\n--- COUVERTURE DE CHANGE (HEDGE) ---")
  print("Entrez les donnees dans l'ordre de")
  print("l'enonce (taux FX en Base/Locale).")
  rl = gp("Perf. locale non hedgee")
  f0 = gf("Taux forward marche F0")
  s0 = gf("Taux spot debut S0")
  s1 = gf("Taux spot fin S1")
  print("iH = taux de la devise de base (ex : EUR),")
  print("iL = taux de la devise locale (ex : USD).")
  ih = gp("Taux monetaire dev. hedgee iH")
  il = gp("Taux monetaire dev. locale iL")
  y = gdef("Fraction d'annee y", "30/360")

  rs = s1 / s0 - 1.0
  rb = (1.0 + rl) * (1.0 + rs) - 1.0
  rf = f0 / s0 - 1.0
  rh = rf - rs
  f0t = s0 * (1.0 + ih * y) / (1.0 + il * y)
  rd = f0t / s0 - 1.0
  xcb = (f0 - f0t) / s0
  rc = rl + rl * rs

  print("\n1. Devise de base & taux forward :")
  tbl(["Indicateur", "Valeur"], [
    ["Perf. spot (R_Spot)", fp(rs, 3)],
    ["Perf. base (R_Base)", fp(rb, 3)],
    ["Perf. forward", fp(rf, 3)],
    ["Perf. hedge (R_H)", fp(rh, 3)],
    ["Perf. hedgee (Fwd)", fp(rb + rh, 3)]
  ])
  pause()
  print("\n2. Decomposition via taux d'interet :")
  tbl(["Indicateur", "Valeur"], [
    ["Locale + croise", fp(rc, 3)],
    ["Forward theo F0", fn(f0t, 6)],
    ["Diff. de taux", fp(rd, 3)],
    ["Cross-curr. basis", fp(xcb, 4)],
    ["Perf. hedgee (Tx)", fp(rc + rd + xcb, 3)]
  ])

def main():
  while True:
    calculer_hedge_change()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
