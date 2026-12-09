# Valeurs, change & perfs — module independant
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

# 1. VALEURS, CHANGE, CHAINAGE & ECARTS
def analyser_serie_et_change():
  print("\n--- VALEURS, CHANGE & PERFS ---")
  print("Que souhaitez-vous saisir ?")
  print("1. Valeurs ou taux FX (V0, V1...)")
  print("2. Performances en % (R1, R2...)")
  mode = gi("Votre choix", 1)

  if mode == 1:
    print("\nEntrez vos valeurs ou taux de change.")
    print("Laissez vide + EXE apres la derniere.")
    vs = []
    while True:
      v = gf_opt("Valeur V" + str(len(vs)))
      if v is None:
        break
      vs.append(v)
    if len(vs) < 2:
      return
    n = len(vs) - 1
    rfx = []
    rows = [["0", "-", "-", "-", "1.0000"]]
    ind = 1.0
    for i in range(1, len(vs)):
      va = vs[i] - vs[i-1]
      tv = vs[i] / vs[i-1] - 1.0
      cm = vs[i] / vs[i-1]
      rfx.append(tv)
      ind *= cm
      rows.append([str(i), fn(va,4), fp(tv,2), fn(cm,4), fn(ind,4)])
    rcum = ind - 1.0
    print("\nTableau complet de la serie :")
    tbl(["t", "VA", "TV", "CM", "Ind"], rows)
    print("Variation cumulee =", fp(rcum, 3))
    print("Variation inverse =", fp((1+rcum)**(-1)-1, 3))
    if n > 1:
      print("Taux annualise    =", fp((1+rcum)**(1/n)-1, 3))

    print("\nConvertir des perfs avec ces taux ?")
    print("Saisissez Rp1 (%) ou EXE vide=arreter")
    r1 = gp_opt("Perf. Ptf periode 1")
    if r1 is None:
      return
    rp1 = [r1] + [gp("Perf. Ptf periode " + str(i+1)) for i in range(1, n)]
    print("\nAjouter un benchmark ?")
    print("Saisissez Rb1 (%) ou EXE vide=passer")
    b1 = gp_opt("Perf. Bmk periode 1")
    rp2 = [round((1+rp1[i])*(1+rfx[i])-1, 4) for i in range(n)]
    cp1, cp2 = cum(rp1), cum(rp2)
    print("Perfs converties arrondies a 2 dec. (methode du cours) :")
    print("les cumules sont chaines sur ces valeurs arrondies.")
    ap1, ap2 = (1+cp1)**(1/n)-1, (1+cp2)**(1/n)-1

    if b1 is None:
      r_out = [["P"+str(i+1), fp(rp1[i]), fp(rfx[i]), fp(rp2[i])] for i in range(n)]
      r_out.append(["Cum", fp(cp1), fp(rcum), fp(cp2)])
      if n > 1:
        r_out.append(["Ann", fp(ap1), fp((1+rcum)**(1/n)-1), fp(ap2)])
      print("\nPerformances converties :")
      tbl(["P", "Rp1", "R_FX", "Rp2"], r_out)
    else:
      rb1 = [b1] + [gp("Perf. Bmk periode " + str(i+1)) for i in range(1, n)]
      rb2 = [round((1+rb1[i])*(1+rfx[i])-1, 4) for i in range(n)]
      cb1, cb2 = cum(rb1), cum(rb2)
      ab1, ab2 = (1+cb1)**(1/n)-1, (1+cb2)**(1/n)-1
      r_p = [["P"+str(i+1), fp(rp1[i]), fp(rb1[i]), fp(rp2[i]), fp(rb2[i])] for i in range(n)]
      r_p.append(["Cum", fp(cp1), fp(cb1), fp(cp2), fp(cb2)])
      if n > 1:
        r_p.append(["Ann", fp(ap1), fp(ab1), fp(ap2), fp(ab2)])
      print("\nPerformances en Dev1 et Dev2 :")
      tbl(["P", "Rp1", "Rb1", "Rp2", "Rb2"], r_p)
      pause()
      r_e = [["P"+str(i+1), fp(rp1[i]-rb1[i]), fp(rp2[i]-rb2[i]),
              fp((1+rp1[i])/(1+rb1[i])-1), fp((1+rp2[i])/(1+rb2[i])-1)] for i in range(n)]
      r_e.append(["Cum", fp(cp1-cb1), fp(cp2-cb2),
                  fp((1+cp1)/(1+cb1)-1), fp((1+cp2)/(1+cb2)-1)])
      if n > 1:
        r_e.append(["Ann", fp(ap1-ab1), fp(ap2-ab2),
                    fp((1+ap1)/(1+ab1)-1), fp((1+ap2)/(1+ab2)-1)])
      print("\nEcarts Arith(EA) et Geo(EG) :")
      tbl(["P", "EA1", "EA2", "EG1", "EG2"], r_e)

  else:
    print("\nEntrez les perfs en % (R1, R2...).")
    print("Laissez vide + EXE apres la derniere.")
    rp = []
    while True:
      r = gp_opt("Perf. periode " + str(len(rp)+1))
      if r is None:
        break
      rp.append(r)
    if not rp:
      return
    n = len(rp)
    ind = 1.0
    rows = []
    for i, r in enumerate(rp):
      ind *= (1.0 + r)
      rows.append(["P"+str(i+1), fp(r), fn(ind,4), fp(math.log(1+r),2)])
    cp = ind - 1.0
    print("\nChainage, indice et perf. log :")
    tbl(["P", "Perf", "Indice", "Log"], rows)
    print("Perf. cumulee =", fp(cp, 3))
    y = gf("Duree annees y (EXE=" + str(n) + ")", n)
    if y > 0:
      if y < 1:
        print("Attention GIPS : y < 1 an !")
      print("Perf. annualisee =", fp((1+cp)**(1/y)-1, 3))

    print("\nComparer avec un benchmark ?")
    print("Saisissez Rb1 (%) ou EXE vide=arreter")
    b1 = gp_opt("Perf. Bmk periode 1")
    if b1 is None:
      return
    rb = [b1] + [gp("Perf. Bmk periode " + str(i+1)) for i in range(1, n)]
    cb = cum(rb)
    re = [["P"+str(i+1), fp(rp[i]), fp(rb[i]), fp(rp[i]-rb[i]),
           fp((1+rp[i])/(1+rb[i])-1)] for i in range(n)]
    re.append(["Cum", fp(cp), fp(cb), fp(cp-cb), fp((1+cp)/(1+cb)-1)])
    if y > 0:
      ap = (1+cp)**(1/y)-1
      ab = (1+cb)**(1/y)-1
      re.append(["Ann", fp(ap), fp(ab), fp(ap-ab), fp((1+ap)/(1+ab)-1)])
    print("\nEcarts Portefeuille vs Benchmark :")
    tbl(["P", "Rp", "Rb", "EA", "EG"], re)

def main():
  while True:
    analyser_serie_et_change()
    if gi("Nouveau calcul ? 1=oui, 0=quitter", 0) == 0:
      break

main()
