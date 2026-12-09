# Chainage multi-periodes (GRAP) — module independant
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

# 4. CHAINAGE CONTRIBUTIONS & GRAP
def chainer_multi_periodes():
  print("\n--- CHAINAGE MULTI-PERIODES ---")
  print("Entrez les perfs du portefeuille RP")
  print("par periode (EXE vide apres derniere).")
  rps = []
  while True:
    r = gp_opt("Perf. Ptf RP periode " + str(len(rps)+1))
    if r is None:
      break
    rps.append(r)
  if len(rps) < 2:
    return
  t = len(rps)
  print("Perf. Ptf cumulee =", fp(cum(rps), 3))

  print("\nPour le chainage GRAP, entrez les")
  print("perfs du benchmark RB (EXE vide=passer)")
  b1 = gp_opt("Perf. Bmk RB periode 1")
  if b1 is not None:
    rbs = [b1] + [gp("Perf. Bmk RB periode " + str(i+1)) for i in range(1, t)]
    print("Perf. Bmk cumulee =", fp(cum(rbs), 3))
    print("Ecart cumule      =", fp(cum(rps)-cum(rbs), 3))
    print("\nEntrez chaque effet a chainer (GRAP).")
    print("Laissez le nom vide + EXE pour finir.")
    rows_g = []
    while True:
      nm = input("Nom effet (EXE vide=fin): ").strip()
      if nm == "":
        break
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
  print("Nom de l'actif ou EXE vide=terminer")
  rows_c = []
  while True:
    nm = input("Actif (EXE vide=fin): ").strip()
    if nm == "":
      break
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
    if gi("Nouveau calcul ? 1=oui, 0=quitter", 0) == 0:
      break

main()
