# Ratios de risque (Sharpe, IR, Jensen, beta) — module independant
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

# 7. RATIOS DE RISQUE
def ratios_risque():
  print("\n--- RATIOS DE RISQUE ---")
  print("1. Sharpe / Information Ratio / TE")
  print("2. Jensen (alpha) et beta")
  c = gi("Votre choix (1 ou 2)")
  if c == 1:
    rp = gp("Perf. portefeuille Rp")
    rf = gpo("Taux sans risque Rf")
    sg = gpo("Volatilite portefeuille sigma_p")
    if rf is not None and sg:
      print("Sharpe = (Rp-Rf)/sigma_p =", fn((rp - rf) / sg, 3))
    else:
      print("Sharpe : il manque Rf ou sigma_p.")
    rb = gpo("Perf. benchmark Rb")
    te = gpo("Tracking error TE")
    if rb is not None and te:
      print("Exces de perf. (Rp-Rb) =", fp(rp - rb, 3))
      print("Information Ratio =", fn((rp - rb) / te, 3))
      print("Rappel : pour un gerant actif, c'est l'IR")
      print("qui compte, pas le Sharpe seul.")
    else:
      print("IR : il manque Rb ou TE.")
  elif c == 2:
    rp = gp("Perf. portefeuille Rp")
    rf = gp("Taux sans risque Rf")
    rm = gp("Perf. marche / benchmark Rm")
    if gi("Beta connu ? 1=oui, 0=non (cov/var)") == 1:
      bt = gf("Beta")
    else:
      cv = gf("Covariance Rp,Rm (en decimal, ex: 0,004)")
      vr = gf("Variance Rm (en decimal, ex: 0,01)")
      bt = cv / vr if vr != 0 else 0
      print("Beta = cov/var =", fn(bt, 3))
    al = rp - (rf + bt * (rm - rf))
    print("Alpha de Jensen =", fp(al, 3))
    print("Alpha > 0 : surperformance ajustee du risque.")

def main():
  while True:
    ratios_risque()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
