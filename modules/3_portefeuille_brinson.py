# Portefeuille & attribution Brinson — module independant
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

# 3. PORTEFEUILLE, POCHES & ATTRIBUTION
def analyser_portefeuille_attribution():
  print("\n--- PORTEFEUILLE & ATTRIBUTION ---")
  print("Comment saisissez-vous le portefeuille?")
  print("1. Valeurs MV0, MV1 et flux CF1")
  print("2. Poids Wp (%) et Perf Rp (%)")
  mp = gi("Votre choix (1 ou 2)")
  print("\nEntrez chaque classe d'actifs.")
  nc = gi("Nombre de classes")
  noms, wp, rp = [], [], []
  if mp == 1:
    v0s, v1s, f1s = [], [], []
    for _ in range(nc):
      nm = gnom("Nom classe")
      noms.append(nm[:5])
      v0s.append(gf("  Valeur debut MV0"))
      v1s.append(gf("  Valeur fin MV1"))
      f1s.append(gf("  Flux fin CF1 (0 si aucun)"))
    v0t = sum(v0s)
    for i in range(len(noms)):
      wp.append(v0s[i] / v0t)
      rp.append((v1s[i] - f1s[i]) / v0s[i] - 1.0)
  else:
    for _ in range(nc):
      nm = gnom("Nom classe")
      noms.append(nm[:5])
      wp.append(gp("  Poids debut Wp"))
      rp.append(gp("  Performance Rp"))

  n = len(noms)
  sw = sum(wp)
  cp = [wp[i] * rp[i] for i in range(n)]
  sc = sum(cp)
  rtp = sc / sw if sw != 0 else 0
  pr = [[noms[i], fp(wp[i],1), fp(rp[i],2), fp(cp[i],2)] for i in range(n)]
  pr.append(["Tot", fp(sw,1), fp(rtp,2), fp(sc,2)])
  print("\nRecapitulatif Portefeuille / Poche :")
  tbl(["Cl", "Wp", "Rp", "Cp"], pr)
  if abs(sw - 1.0) > 1e-4:
    print("Perf. rebased poche =", fp(rtp, 3))

  print("\nCalculer l'attribution Brinson-Fachler")
  print("contre un benchmark ?")
  if gi("1=Oui, 0=Non") != 1:
    return

  print("\nSaisissez le benchmark (Wb=0 si absent).")
  print("Pour chaque classe : Wb puis Rb.")
  wb, rb = [], []
  for i in range(n):
    w = gp("Poids Bmk " + noms[i] + " Wb (0 si absent)")
    if w == 0:
      r = rp[i]
    else:
      r = gp("Perf. Bmk " + noms[i] + " Rb")
    wb.append(w); rb.append(r)
  rtb = sum([wb[i] * rb[i] for i in range(n)])

  r_ex = []
  for i in range(n):
    cb = wb[i] * rb[i]
    r_ex.append([noms[i], fp(wp[i]-wb[i],1), fp(rp[i]-rb[i],2), fp(cp[i]-cb,2)])
  r_ex.append(["Tot", "0.0%", fp(rtp-rtb,2), fp(sc-rtb,2)])
  print("\nEcarts (Poids, Perf, Contrib) :")
  tbl(["Cl", "dW", "dR", "dC"], r_ex)
  pause()

  rows2, rows3 = [], []
  sa = ss2 = ss3 = si = 0.0
  for i in range(n):
    if wb[i] == 0:
      a = wp[i] * (rp[i] - rtb)
      s2 = s3 = it = 0.0
    else:
      a = (wp[i] - wb[i]) * (rb[i] - rtb)
      s2 = wp[i] * (rp[i] - rb[i])
      s3 = wb[i] * (rp[i] - rb[i])
      it = (wp[i] - wb[i]) * (rp[i] - rb[i])
    sa += a; ss2 += s2; ss3 += s3; si += it
    rows2.append([noms[i], fp(a,3), fp(s2,3), fp(a+s2,3)])
    rows3.append([noms[i], fp(a,2), fp(s3,2), fp(it,2), fp(a+s3+it,2)])
  rows2.append(["Tot", fp(sa,3), fp(ss2,3), fp(sa+ss2,3)])
  rows3.append(["Tot", fp(sa,2), fp(ss3,2), fp(si,2), fp(sa+ss3+si,2)])

  print("\nAttribution (modele a 2 effets, celui du cours) :")
  print("Alloc = Brinson-Fachler, Selec = poids Ptf.")
  tbl(["Cl", "Alloc", "Selec", "Tot"], rows2)
  print("RP=", fp(rtp,3), "| RB=", fp(rtb,3))
  print("Ecart total =", fp(rtp - rtb, 3))
  print("Pour chainer 2 periodes : menu 4, avec RP, RB,")
  print("Alloc et Selec de chaque periode.")
  pause()
  print("\nAttribution (modele a 3 effets, BHB) :")
  print("Selec = poids Bmk, + effet Interaction.")
  tbl(["Cl", "A", "S", "I", "Tot"], rows3)

def main():
  while True:
    analyser_portefeuille_attribution()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
