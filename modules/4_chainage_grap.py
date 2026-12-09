# Chainage multi-periodes (GRAP) — module independant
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

# 4. CHAINAGE CONTRIBUTIONS & GRAP
def chainer_multi_periodes():
  print("\n--- CHAINAGE MULTI-PERIODES ---")
  print("Entrez les perfs du portefeuille RP")
  print("par periode.")
  t = gi("Nombre de periodes")
  if t < 2:
    return
  rps = [gp("Perf. Ptf RP periode " + str(i+1)) for i in range(t)]
  print("Perf. Ptf cumulee =", fp(cum(rps), 3))

  print("\nPour le chainage GRAP, entrez les")
  print("perfs du benchmark RB.")
  if gi("Benchmark connu ? 1=oui, 0=non") == 1:
    rbs = [gp("Perf. Bmk RB periode " + str(i+1)) for i in range(t)]
    print("Perf. Bmk cumulee =", fp(cum(rbs), 3))
    print("Ecart cumule      =", fp(cum(rps)-cum(rbs), 3))
    print("\nEntrez chaque effet a chainer (GRAP).")
    ne = gi("Nombre d'effets")
    rows_g = []
    for _ in range(ne):
      nm = gnom("Nom effet")
      es = [gp("  " + nm + " P" + str(i+1)) for i in range(t)]
      ec = es[0]
      rpc = rps[0]
      for i in range(1, t):
        ec = ec * (1.0 + rbs[i]) + es[i] * (1.0 + rpc)
        rpc = (1.0 + rpc) * (1.0 + rps[i]) - 1.0
      rows_g.append([nm[:10], fp(ec, 4)])
      print("  => GRAP", nm, "=", fp(ec, 4))
    if rows_g:
      print("\nRecapitulatif chainage GRAP :")
      tbl(["Effet", "Cumul GRAP"], rows_g)

  print("\nChainer des contributions d'actifs ?")
  na = gi("Nombre d'actifs (0=aucun)")
  rows_c = []
  for _ in range(na):
    nm = gnom("Actif")
    cs = [gp("  Contrib " + nm + " P" + str(i+1)) for i in range(t)]
    cc = 0.0
    rc = 0.0
    for i in range(t):
      cc += cs[i] * (1.0 + rc)
      rc = (1.0 + rc) * (1.0 + rps[i]) - 1.0
    rows_c.append([nm[:10], fp(cc, 4)])
    print("  => Contrib. cumulee =", fp(cc, 4))
  if rows_c:
    print("\nRecapitulatif contributions :")
    tbl(["Actif", "Contrib. cum"], rows_c)

def main():
  while True:
    chainer_multi_periodes()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
