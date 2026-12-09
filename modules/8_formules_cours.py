# Formules du cours — module independant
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

# 8. FORMULES DU COURS (MODULE)
def formules_cours():
  print("\n--- FORMULES DU COURS ---")
  print("1. Circularite d'indice")
  print("2. Inversion de change")
  print("3. Regle TWR vs MWR (matrice)")
  print("4. BHR et performance log")
  print("5. Portefeuilles notionnels Q1-Q4")
  print("6. Annualisation GIPS")
  print("7. Rappel : liste des formules")
  print("8. Perf. d'un sous-ensemble (rebasage)")
  c = gi("Votre choix (1 a 8)")
  if c == 1:
    i0t = gf("Indice I(0->t)")
    itT = gf("Indice I(t->T)")
    i0T = i0t * itT
    print("I(0->T) = I(0->t) x I(t->T) =", fn(i0T, 4))
    print("R(t->T) = I(0->T)/I(0->t) - 1 =", fp(itT - 1, 3))
    print("R(0->T) =", fp(i0T - 1, 3))
  elif c == 2:
    r = gp("Taux de variation R$/E (sens inverse)")
    print("R(E/$) = (1+R$/E)^(-1) - 1 =", fp((1 + r) ** (-1) - 1, 3))
    rl = gp("Perf. locale R_locale")
    rfx = gp("Perf. change R_change")
    print("Perf. convertie =", fp((1 + rl) * (1 + rfx) - 1, 3))
  elif c == 3:
    print("Flux : 1=apport, -1=desinvestissement, 0=aucun")
    fl = gi("Signe du flux (1, -1 ou 0)")
    print("Perf. de la periode : 1=positive, -1=negative")
    pf = gi("Signe de la perf. (1 ou -1)")
    if fl == 0:
      print("Sans flux : MWR = TWR.")
    elif (fl == 1 and pf == 1) or (fl == -1 and pf == -1):
      print("MWR > TWR.")
    else:
      print("MWR < TWR.")
    print("Matrice : apports+hausse ou retraits+baisse")
    print("-> MWR > TWR ; cas inverses -> MWR < TWR.")
  elif c == 4:
    p0 = gf("Prix de depart P0")
    p1 = gf("Prix de fin P1")
    d1 = gf("Dividende D1 (0 si aucun)")
    print("BHR = (P1+D1)/P0 - 1 =", fp((p1 + d1) / p0 - 1, 3))
    print("Entrez les perfs.")
    np_ = gi("Nombre de periodes")
    rs = [gp("Perf. periode " + str(i+1)) for i in range(np_)]
    if rs:
      print("Rlog cumulee = somme ln(1+R) =",
            fp(sum([math.log(1 + r) for r in rs]), 3))
      print("R arith. cumulee =", fp(cum(rs), 3))
      print("Rlog est additive et symetrique,")
      print("la perf. arith. ne l'est pas.")
  elif c == 5:
    print("Entrez chaque classe (W en %, R en %).")
    nc = gi("Nombre de classes")
    noms, wp, rp, wb, rb = [], [], [], [], []
    for _ in range(nc):
      nm = gnom("Nom classe")
      noms.append(nm[:5])
      wp.append(gp("  Poids Ptf Wp"))
      rp.append(gp("  Perf. Ptf Rp"))
      w = gp("  Poids Bmk Wb (0 si absent)")
      wb.append(w)
      if w == 0:
        rb.append(rp[-1])
      else:
        rb.append(gp("  Perf. Bmk Rb"))
    q1 = sum([wb[i] * rb[i] for i in range(len(noms))])
    q2 = sum([wp[i] * rb[i] for i in range(len(noms))])
    q3 = sum([wb[i] * rp[i] for i in range(len(noms))])
    q4 = sum([wp[i] * rp[i] for i in range(len(noms))])
    tbl(["Portefeuille", "Valeur"], [
      ["Q1 = Bmk", fp(q1, 2)],
      ["Q2 = Wp x Rb", fp(q2, 2)],
      ["Q3 = Wb x Rp", fp(q3, 2)],
      ["Q4 = Ptf", fp(q4, 2)]
    ])
    print("Surperformance totale Q4-Q1 =", fp(q4 - q1, 2))
    print("Alloc BF = Q2-Q1, Selec = Q3-Q1,")
    print("Inter = Q4-Q3-Q2+Q1.")
  elif c == 6:
    r = gp("Performance sur la periode")
    y = gf("Duree en annees y (ex: 3/12)")
    if y < 1:
      print("GIPS : interdiction d'annualiser")
      print("une perf. mesuree sur moins d'un an.")
    elif y > 0:
      print("Perf. annualisee =", fp((1 + r) ** (1 / y) - 1, 3))
  elif c == 7:
    print("VA = VT-V0 | TV = VT/V0-1 | CM = VT/V0")
    print("R cum = prod(1+R)-1 | Ry = (1+R)^(1/y)-1")
    print("EA = Rp-Rb | EG = (1+Rp)/(1+Rb)-1")
    print("TWR : chaine des sous-periodes, flux neutr.")
    print("SDR = [VT-(V0+SF)]/[V0+0,5xSF]")
    print("MDR : poids (dT-dt)/(dT-d0) au lieu de 0,5")
    print("VLt = Vt/Nt | Nt = Nt-1 + Ft-1/VLt-1")
    print("Ci = W0 x Ri | BHR = (P1+D1)/P0-1")
    print("Rlog = ln(1+R) | Rbrut = (1+Rnet)/(1-f)^y-1")
    print("PR = P1/P0-1 | DY = D1/P0 | TR = PR+DY")
    print("CPR = (P1-P0)/base | IR = (CC1+C1-CC0)/base")
    print("Alloc BF = (wp-wb)(Rb-Rb tot) | BHB : (wp-wb)Rb")
    print("Selec = wb(Rp-Rb) | Inter = (wp-wb)(Rp-Rb)")
    print("Sharpe = (Rp-Rf)/sigma | IR = (Rp-Rb)/TE")
    print("Jensen : alpha = Rp-[Rf+beta(Rm-Rf)]")
    print("Wj = Vj/Vtot | somme des W = 1 a une date")
    print("Les poids s'additionnent a une date,")
    print("pas dans le temps.")
    print("Pas de contribution calculable pour le TRI.")
    print("Dividende : flux externe pour l'action,")
    print("interne pour le portefeuille. Frais :")
    print("flux interne en brut, externe en net.")
    print("Ecart geometrique : invariant au change,")
    print("chainable dans le temps.")
  elif c == 8:
    print("Perf. d'un sous-ensemble : on rebase")
    print("les poids sur le sous-ensemble.")
    print("Entrez chaque classe du sous-ensemble")
    print("(W en % du portefeuille total, R en %).")
    nc = gi("Nombre de classes")
    ws, rs = [], []
    for _ in range(nc):
      gnom("Nom classe")
      ws.append(gp("  Poids W0"))
      rs.append(gp("  Perf. R"))
    if ws:
      sw = sum(ws)
      print("Somme des poids du sous-ensemble =",
            fp(sw, 3))
      print("R sous-ensemble = SOMMEPROD(W;R)/SOMME(W) =",
            fp(sum([ws[i] * rs[i] for i in range(len(ws))]) / sw, 3))

def main():
  while True:
    formules_cours()
    if gi("Nouveau calcul ? 1=oui, 0=non") == 0:
      break

main()
