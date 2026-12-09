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

# 2. FONDS AVEC FLUX : TWR, VL, DIETZ, TRI
def solve_tri(v0, vt, fs, ws):
  def f(r):
    s = v0 * (1.0 + r) - vt
    for fl, w in zip(fs, ws):
      s += fl * ((1.0 + r) ** w)
    return s
  lo, hi = -0.9999, 10.0
  flo = f(lo)
  for _ in range(100):
    m = 0.5 * (lo + hi)
    fm = f(m)
    if abs(fm) < 1e-10:
      return m
    if (flo > 0 and fm > 0) or (flo < 0 and fm < 0):
      lo, flo = m, fm
    else:
      hi = m
  return 0.5 * (lo + hi)

def evaluer_fonds_et_flux():
  print("\n--- TWR, PARTS/VL, DIETZ & TRI ---")
  print("Les valeurs Vt sont-elles AVANT")
  print("le flux externe du jour ?")
  print("1. Oui : Vt avant flux (cas du")
  print("   tableau : V 30/11 = 1 200 000")
  print("   avant l'apport de 1 000 000)")
  print("2. Non : Vt apres flux du jour")
  conv = gi("Convention", 1)
  print("\nSaisissez V0, F0, V1, F1...")
  print("(Flux >0 entree, <0 sortie, 0=aucun)")
  print("Laissez V vide + EXE apres la fin.")
  vs, fs = [], []
  while True:
    i = len(vs)
    v = gf_opt("Date t" + str(i) + " - Valeur V" + str(i))
    if v is None:
      break
    f = gf("Date t" + str(i) + " - Flux F" + str(i), 0)
    vs.append(v); fs.append(f)
  if len(vs) < 2:
    return
  vl0 = gf("VL de depart VL0", 100)
  vc = [vs[i] - fs[i] if conv == 2 else vs[i] for i in range(len(vs))]
  nt = vc[0] / vl0
  vlt = vl0
  cm = 1.0
  rows = [["t0", "-", fn(nt, 1), fn(vlt, 2)]]
  for i in range(1, len(vs)):
    if conv == 1:
      r = vs[i] / (vs[i-1] + fs[i-1]) - 1.0
    else:
      r = (vs[i] - fs[i]) / vs[i-1] - 1.0
    cm *= (1.0 + r)
    nt = nt + fs[i-1] / vlt
    vlt = vc[i] / nt
    rows.append(["t"+str(i), fp(r), fn(nt, 1), fn(vlt, 2)])
  twr_tot = cm - 1.0
  print("\nTableau TWR, Parts et VL :")
  tbl(["t", "TWR", "Parts", "VL"], rows)
  print("TWR cumule total =", fp(twr_tot, 3))
  print("Arrondi QCM : TWR =", fp(round(twr_tot, 4), 2))

  nz = [(i, fs[i]) for i in range(len(fs)) if fs[i] != 0]
  sf = sum([x[1] for x in nz])
  pnl = vc[-1] - (vc[0] + sf)
  sdr = pnl / (vc[0] + 0.5 * sf)
  print("\nResultats Money-Weighted (MWR) :")
  print("Gain/Perte (P&L)   =", fn(pnl, 2))
  print("Dietz simple (SDR) =", fp(sdr, 3))

  if nz:
    print("\nPour Dietz modifie (MDR) et TRI :")
    print("Entrez le poids temps (ex: 31/92)")
    print("ou laissez vide + EXE pour passer.")
    w0 = gf_opt("Poids temps flux 1")
    if w0 is not None:
      ws = [w0]
      for k in range(1, len(nz)):
        ws.append(gf("Poids temps flux " + str(k+1)))
      fls = [x[1] for x in nz]
      mdr = pnl / (vc[0] + sum([fls[k]*ws[k] for k in range(len(fls))]))
      tri = solve_tri(vc[0], vc[-1], fls, ws)
      print("Dietz modifie (MDR)=", fp(mdr, 3))
      print("TRI sur la periode =", fp(tri, 3))
      print("Arrondi QCM : SDR =", fp(round(sdr, 4), 2),
            "| MDR =", fp(round(mdr, 4), 2))
      if tri < twr_tot:
        print("TRI < TWR : l'apport a precede une baisse.")
      elif tri > twr_tot:
        print("TRI > TWR : l'apport a precede une hausse.")
      else:
        print("TRI = TWR : pas d'effet de timing des flux.")

  print("\nAjuster le TWR pour frais annuels ?")
  f_ann = gp_opt("Frais f (EXE vide=passer)")
  if f_ann is not None:
    y = gf("Duree en annees (ex: 3/12)")
    rb = (1 + twr_tot) / ((1 - f_ann) ** y) - 1
    rn = (1 + twr_tot) * ((1 - f_ann) ** y) - 1
    print("Si TWR net -> Brut =", fp(rb, 3))
    print("Si TWR brut -> Net =", fp(rn, 3))

# 3. PORTEFEUILLE, POCHES & ATTRIBUTION
def analyser_portefeuille_attribution():
  print("\n--- PORTEFEUILLE & ATTRIBUTION ---")
  print("Comment saisissez-vous le portefeuille?")
  print("1. Valeurs MV0, MV1 et flux CF1")
  print("2. Poids Wp (%) et Perf Rp (%)")
  mp = gi("Votre choix", 1)
  print("\nEntrez chaque classe d'actifs.")
  print("Laissez le nom vide + EXE pour finir.")
  noms, wp, rp = [], [], []
  if mp == 1:
    v0s, v1s, f1s = [], [], []
    while True:
      nm = input("Nom classe (EXE vide=fin): ").strip()
      if nm == "":
        break
      noms.append(nm[:5])
      v0s.append(gf("  Valeur debut MV0"))
      v1s.append(gf("  Valeur fin MV1"))
      f1s.append(gf("  Flux fin CF1", 0))
    if not noms:
      return
    v0t = sum(v0s)
    for i in range(len(noms)):
      wp.append(v0s[i] / v0t)
      rp.append((v1s[i] - f1s[i]) / v0s[i] - 1.0)
  else:
    while True:
      nm = input("Nom classe (EXE vide=fin): ").strip()
      if nm == "":
        break
      noms.append(nm[:5])
      wp.append(gp("  Poids debut Wp"))
      rp.append(gp("  Performance Rp"))
    if not noms:
      return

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
  if gi("1=Oui, 0=Non", 1) != 1:
    return

  print("\nSaisissez le benchmark (Wb=0 si absent)")
  print("Pour chaque classe : Wb puis Rb.")
  print("Si Wb=0, laissez Rb vide (= Rp).")
  wb, rb = [], []
  for i in range(n):
    w = gp("Poids Bmk " + noms[i] + " Wb", 0)
    r = gp("Perf. Bmk " + noms[i] + " Rb", round(rp[i] * 100.0, 2))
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
  y = gf("Fraction d'annee y", "30/360")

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
  c = gi("Votre choix", 1)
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
    fl = gi("Signe du flux", 1)
    print("Perf. de la periode : 1=positive, -1=negative")
    pf = gi("Signe de la perf.", 1)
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
    d1 = gf("Dividende D1", 0)
    print("BHR = (P1+D1)/P0 - 1 =", fp((p1 + d1) / p0 - 1, 3))
    print("Entrez les perfs (EXE vide apres derniere).")
    rs = []
    while True:
      r = gp_opt("Perf. periode " + str(len(rs) + 1))
      if r is None:
        break
      rs.append(r)
    if rs:
      print("Rlog cumulee = somme ln(1+R) =",
            fp(sum([math.log(1 + r) for r in rs]), 3))
      print("R arith. cumulee =", fp(cum(rs), 3))
      print("Rlog est additive et symetrique,")
      print("la perf. arith. ne l'est pas.")
  elif c == 5:
    print("Entrez chaque classe (W en %, R en %).")
    print("Laissez le nom vide + EXE pour finir.")
    noms, wp, rp, wb, rb = [], [], [], [], []
    while True:
      nm = input("Nom classe (EXE vide=fin): ").strip()
      if nm == "":
        break
      noms.append(nm[:5])
      wp.append(gp("  Poids Ptf Wp"))
      rp.append(gp("  Perf. Ptf Rp"))
      wb.append(gp("  Poids Bmk Wb", 0))
      rb.append(gp("  Perf. Bmk Rb", round(rp[-1] * 100.0, 2)))
    if not noms:
      return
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
    print("Nom vide + EXE pour finir.")
    ws, rs = [], []
    while True:
      nm = input("Nom classe (EXE vide=fin): ").strip()
      if nm == "":
        break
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
    print("\n=== ANALYSE DE PERFORMANCE M222 ===")
    print("1. Analyser valeurs, taux de change")
    print("   ou perfs (cumul, ann, ecarts)")
    print("2. Evaluer un fonds avec flux")
    print("   (TWR, parts/VL, Dietz, TRI, frais)")
    print("3. Analyser un portefeuille : poids,")
    print("   poches, contrib. et attribution")
    print("4. Chainer contributions et effets")
    print("   d'attribution sur N periodes(GRAP)")
    print("5. Calculer une perf. hedgee")
    print("   (forward, taux d'interet et XCB)")
    print("6. Decomposer un titre ou des frais")
    print("   (actions, obligations, brut/net)")
    print("7. Ratios de risque (Sharpe, IR,")
    print("   Jensen, tracking error, beta)")
    print("8. Formules du cours (circularite,")
    print("   TWR vs MWR, BHR, log, Q1-Q4, GIPS)")
    print("0. Quitter")
    c = gi("Votre choix", 0)
    if c == 0:
      break
    elif c == 1:
      analyser_serie_et_change()
    elif c == 2:
      evaluer_fonds_et_flux()
    elif c == 3:
      analyser_portefeuille_attribution()
    elif c == 4:
      chainer_multi_periodes()
    elif c == 5:
      calculer_hedge_change()
    elif c == 6:
      decomposer_titre_et_frais()
    elif c == 7:
      ratios_risque()
    elif c == 8:
      formules_cours()
    pause()

if __name__ == "__main__":
  main()
