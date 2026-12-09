# Titres & frais (actions, obligations, brut/net) — module independant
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

# 6. TITRES (ACTIONS/OBLIG) ET FRAIS
def decomposer_titre_et_frais():
  print("\n--- TITRES & FRAIS DE GESTION ---")
  print("1. Action : Price, Dividend & Total")
  print("2. Obligation : Capital, Income & Tot")
  print("3. Frais : passer de Brut <-> Net")
  c = gi("Votre choix (1, 2 ou 3)")
  if c == 1:
    p0 = gf("Prix de depart P0")
    p1 = gf("Prix de fin P1")
    d1 = gf("Dividende detache D1 (0 si aucun)")
    pr = p1 / p0 - 1.0
    dy = d1 / p0
    tbl(["Mesure", "Valeur"], [
      ["Price Return (PR)", fp(pr, 3)],
      ["Dividend Yield(DY)", fp(dy, 3)],
      ["Total Return (TR)", fp(pr + dy, 3)]
    ])
  elif c == 2:
    p0 = gf("Clean price depart P0")
    p1 = gf("Clean price fin P1")
    cc0 = gf("Coupon couru depart CC0")
    cc1 = gf("Coupon couru fin CC1")
    c1 = gf("Coupon detache C1 (0 si aucun)")
    den = p0 + cc0
    cpr = (p1 - p0) / den
    ir = (cc1 + c1 - cc0) / den
    tbl(["Mesure", "Valeur"], [
      ["Capital Return", fp(cpr, 4)],
      ["Income Return", fp(ir, 4)],
      ["Total Return", fp(cpr + ir, 4)]
    ])
  elif c == 3:
    f = gp("Taux annuel de frais f")
    y = gf("Duree en annees (ex: 3/12)")
    r = gp("Performance sur la periode")
    rb = (1 + r) / ((1 - f) ** y) - 1
    rn = (1 + r) * ((1 - f) ** y) - 1
    print("\nSelon le sens de votre question :")
    print("Si perf nette -> Brute =", fp(rb, 3))
    print("Si perf brute -> Nette =", fp(rn, 3))

def main():
  while True:
    decomposer_titre_et_frais()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
