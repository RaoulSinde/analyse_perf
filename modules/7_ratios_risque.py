# Ratios de risque (Sharpe, IR, Jensen, beta) — module independant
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

# 7. RATIOS DE RISQUE
def ratios_risque():
  print("\n--- RATIOS DE RISQUE ---")
  print("1. Sharpe / Information Ratio / TE")
  print("2. Jensen (alpha) et beta")
  c = gi("Votre choix", 1)
  if c == 1:
    rp = gp("Perf. portefeuille Rp")
    rf = gp_opt("Taux sans risque Rf")
    sg = gp_opt("Volatilite portefeuille sigma_p")
    if rf is not None and sg:
      print("Sharpe = (Rp-Rf)/sigma_p =", fn((rp - rf) / sg, 3))
    else:
      print("Sharpe : il manque Rf ou sigma_p.")
    rb = gp_opt("Perf. benchmark Rb")
    te = gp_opt("Tracking error TE")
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
    bt = gf_opt("Beta (EXE vide=calcul cov/var)")
    if bt is None:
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
    if gi("Nouveau calcul ? 1=oui, 0=quitter", 0) == 0:
      break

main()
