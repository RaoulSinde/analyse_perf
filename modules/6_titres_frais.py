# Titres & frais (actions, obligations, brut/net) — module independant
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

# 6. TITRES (ACTIONS/OBLIG) ET FRAIS
def decomposer_titre_et_frais():
  print("\n--- TITRES & FRAIS DE GESTION ---")
  print("1. Action : Price, Dividend & Total")
  print("2. Obligation : Capital, Income & Tot")
  print("3. Frais : passer de Brut <-> Net")
  c = gi("Votre choix", 1)
  if c == 1:
    p0 = gf("Prix de depart P0")
    p1 = gf("Prix de fin P1")
    d1 = gf("Dividende detache D1", 0)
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
    c1 = gf("Coupon detache C1", 0)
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
    if gi("Nouveau calcul ? 1=oui, 0=quitter", 0) == 0:
      break

main()
