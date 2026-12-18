"""Lê os CSVs de proposições (EPROCLEG) e gera o resumo por vereador.

Uso:  python scripts/processar.py
Entrada: dados/brutos/proposicoes/*.csv  (formato Windows-1252)
Saída:   dados/processados/proposicoes.json  e  site/dados/radar.json
"""
import csv, json, re, io, glob, os, datetime, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTO = re.compile(r"^(\d{4})/(\d{4})$")
DATA = re.compile(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$")
URL_PORTAL = "https://cmriogrande.cittatec.com.br/portal-publico/app/documentos/proposicoes?ANO={ano}"


def sem_acento(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


def limpa(nome):
    n = sem_acento(nome)
    n = re.sub(r"^VEREADOR(A|\(A\))?\s+", "", n)
    return n.strip()


def ler_csv(caminho):
    texto = open(caminho, "rb").read().decode("cp1252", errors="replace")
    return list(csv.reader(io.StringIO(texto)))


def extrair(linhas):
    regs, atual = [], None
    for lin in linhas:
        cel = [c.strip() for c in lin]
        ne = [c for c in cel if c]
        if not ne:
            continue
        proto = next((c for c in cel[:3] if PROTO.match(c)), None)
        if proto:
            resto = ne[ne.index(proto) + 1:]
            atual = {"protocolo": proto,
                     "documento": resto[0] if resto else "",
                     "autoria": resto[1] if len(resto) > 2 else "",
                     "status": resto[-1] if len(resto) > 1 else "",
                     "data": "", "ementa": ""}
            regs.append(atual)
            continue
        if atual is None:
            continue
        if not atual["data"] and DATA.match(ne[0]):
            atual["data"] = ne[0]
        for c in ne:
            if c.startswith("Ementa:") and not atual["ementa"]:
                atual["ementa"] = " ".join(c[7:].split())
    return regs


def tipo_e_numero(doc):
    base = doc.split("->")[0].strip()
    m = re.match(r"^(.*?)\s+N[º°�]*\s*(\d+)/(\d{4})", base)
    if m:
        return m.group(1).strip(), int(m.group(2)), int(m.group(3))
    return base, None, None


ORDEM = ["rogerio-gomes", "regininha", "juquinha", "nando-ribeiro", "denise-marques", "eninho", "filipe-branco",
         "flavio-maciel", "giovani-moralles", "glauber", "lary", "julio-lamim", "laurinha", "luka", "spotorno",
         "nilton-machado", "rovam-castro", "salomao-moraes", "gaucho-dos-bairros", "fabinho", "repolhinho",
         "karina-rocha"]


def expande(seq):
    return seq


def ler_sessoes():
    """Lê dados/brutos/votacoes/*.txt (presença e votos nominais por sessão).

    Regras: presença 'Q' = fora do exercício (não entra na conta). Quem votou conta como presente,
    mesmo que a lista de presença do portal diga o contrário (há sessões com lista claramente errada).
    Votação com 19+ 'ausentes' é descartada (sem registro real)."""
    n = len(ORDEM)
    pres = {i: 0 for i in ORDEM}
    tot = {i: 0 for i in ORDEM}
    votos = {i: {"sim": 0, "nao": 0, "abstencao": 0, "ausente": 0} for i in ORDEM}
    n_sessoes = n_votacoes = descartadas = corrigidas = 0
    datas = []
    for f in sorted(glob.glob(os.path.join(RAIZ, "dados", "brutos", "votacoes", "*.txt"))):
        for lin in open(f, encoding="utf-8"):
            lin = lin.strip()
            if not lin or lin.startswith("#"):
                continue
            sessao, data, p, vs = lin.split("|", 3)
            p = p.ljust(n, "Q")
            n_sessoes += 1
            datas.append(data)
            votou = [False] * n
            for v in [x for x in vs.split(";") if x]:
                corpo, _, rep = v.partition("*")
                reps = int(rep) if rep else 1
                _, seq = corpo.split(":")
                seq = seq.ljust(n, "-")
                if seq.count("U") >= 19:
                    descartadas += reps
                    continue
                n_votacoes += reps
                for k, c in enumerate(seq):
                    kk = {"F": "sim", "C": "nao", "A": "abstencao", "U": "ausente"}.get(c)
                    if kk:
                        votos[ORDEM[k]][kk] += reps
                    if c in "FCA":
                        votou[k] = True
            for k, c in enumerate(p):
                if c == "Q" and not votou[k]:
                    continue
                tot[ORDEM[k]] += 1
                if c == "P" or votou[k]:
                    pres[ORDEM[k]] += 1
                    if c == "A":
                        corrigidas += 1
    return pres, tot, votos, n_sessoes, n_votacoes, descartadas, corrigidas, (min(datas), max(datas))


def resumo_sessoes(nomes):
    """Uma linha por sessão para as abas 'Sessões e presenças' e 'Votações' (mesmas regras de ler_sessoes)."""
    n = len(ORDEM)
    saida = []
    dbase = os.path.join(RAIZ, "dados", "brutos", "votacoes")
    titulos = json.load(open(os.path.join(dbase, "titulos-votacoes-divergentes-2026.json"), encoding="utf-8"))
    ids = json.load(open(os.path.join(dbase, "ids-sessoes-2026.json"), encoding="utf-8"))
    for f in sorted(glob.glob(os.path.join(RAIZ, "dados", "brutos", "votacoes", "*.txt"))):
        for lin in open(f, encoding="utf-8"):
            lin = lin.strip()
            if not lin or lin.startswith("#"):
                continue
            sessao, data, p, vs = lin.split("|", 3)
            p = p.ljust(n, "Q")
            votou = [False] * n
            nvot = 0
            pos = 0  # posição da votação na sessão (conta também as descartadas)
            divergentes = []
            for v in [x for x in vs.split(";") if x]:
                corpo, _, rep = v.partition("*")
                reps = int(rep) if rep else 1
                _, seq = corpo.split(":")
                seq = seq.ljust(n, "-")
                inicio, pos = pos, pos + reps
                if seq.count("U") >= 19:
                    continue
                nvot += reps
                for k, c in enumerate(seq):
                    if c in "FCA":
                        votou[k] = True
                contra = [nomes[ORDEM[k]] for k, c in enumerate(seq) if c == "C"]
                abst = [nomes[ORDEM[k]] for k, c in enumerate(seq) if c == "A"]
                if contra or abst:
                    mats = [titulos[f"{int(sessao)}:{i}"] for i in range(inicio, inicio + reps) if f"{int(sessao)}:{i}" in titulos]
                    divergentes.append({"sim": seq.count("F"), "nao": contra, "abstencao": abst, "vezes": reps, "materias": mats})
            presentes, ausentes = 0, []
            for k, c in enumerate(p):
                if c == "Q" and not votou[k]:
                    continue
                if c == "P" or votou[k]:
                    presentes += 1
                else:
                    ausentes.append(nomes[ORDEM[k]])
            saida.append({"sessao": int(sessao), "data": data, "link": f"https://cmriogrande.cittatec.com.br/citta/portal-legislativo/sessoes/plenarias/detalhe/{ids[str(int(sessao))]}", "presentes": presentes, "ausentes": ausentes,
                          "votacoes": nvot, "divergentes": divergentes})
    return saida


def todas_votacoes(nomes):
    """Todas as votações nominais, uma linha cada, com o título lido do portal (dados/brutos/votacoes/titulos/NNN.json).
    Se o número de itens do portal não bate com o do nosso arquivo e não dá para alinhar pelo resultado, a sessão fica sem título."""
    n = len(ORDEM)
    dbase = os.path.join(RAIZ, "dados", "brutos", "votacoes")
    ids = json.load(open(os.path.join(dbase, "ids-sessoes-2026.json"), encoding="utf-8"))
    div_titulos = json.load(open(os.path.join(dbase, "titulos-votacoes-divergentes-2026.json"), encoding="utf-8"))
    saida, sem_titulo = [], []
    for f in sorted(glob.glob(os.path.join(dbase, "*.txt"))):
        for lin in open(f, encoding="utf-8"):
            lin = lin.strip()
            if not lin or lin.startswith("#"):
                continue
            sessao, data, p, vs = lin.split("|", 3)
            sessao = int(sessao)
            votac = []
            for v in [x for x in vs.split(";") if x]:
                corpo, _, rep = v.partition("*")
                lab, seq = corpo.split(":")
                for _ in range(int(rep) if rep else 1):
                    votac.append((lab, seq.ljust(n, "-")))
            itens = []
            cam = os.path.join(dbase, "titulos", "%03d.json" % sessao)
            if os.path.exists(cam):
                itens = [i for i in json.load(open(cam, encoding="utf-8"))["itens"] if "Nominal" in i.get("tipo", "")]
            usar = None
            if len(itens) == len(votac):
                usar = itens
            elif itens and len(itens) > len(votac):
                # tenta tirar os itens a mais mantendo a sequência de resultados (A = aprovado, R = rejeitado)
                alvo = "".join(l for l, _ in votac)
                letras = ["A" if i["resultado"].startswith("APROV") else "R" for i in itens]
                import itertools
                for tirar in itertools.combinations(range(len(itens)), len(itens) - len(votac)):
                    rest = [k for k in range(len(itens)) if k not in tirar]
                    if "".join(letras[k] for k in rest) == alvo:
                        usar = None  # ambíguo se houver mais de uma solução: só aceita se única
                        sols = [c for c in itertools.combinations(range(len(itens)), len(itens) - len(votac))
                                if "".join(letras[k] for k in range(len(itens)) if k not in c) == alvo]
                        if len(sols) == 1:
                            usar = [itens[k] for k in range(len(itens)) if k not in sols[0]]
                        break
            if usar is None:
                sem_titulo.append(sessao)
            for k, (lab, seq) in enumerate(votac):
                if seq.count("U") >= 19:
                    continue
                reg = {"s": sessao, "d": data, "r": "Aprovado" if lab == "A" else "Rejeitado" if lab == "R" else lab,
                       "f": seq.count("F"), "c": seq.count("C"), "a": seq.count("A"), "u": seq.count("U")}
                if usar:
                    reg["t"], reg["p"] = usar[k]["titulo"], usar[k]["desc"][:220]
                    reg["u2"] = usar[k]["autor"]
                elif f"{sessao}:{k}" in div_titulos:
                    reg["t"], reg["u2"] = div_titulos[f"{sessao}:{k}"]["titulo"], div_titulos[f"{sessao}:{k}"]["autor"]
                if reg["c"] or reg["a"]:
                    reg["nao"] = [nomes[ORDEM[i]] for i, c in enumerate(seq) if c == "C"]
                    reg["abst"] = [nomes[ORDEM[i]] for i, c in enumerate(seq) if c == "A"]
                saida.append(reg)
    return saida, sem_titulo, ids


def main():
    todos = {}
    for f in sorted(glob.glob(os.path.join(RAIZ, "dados", "brutos", "proposicoes", "*.csv"))):
        for r in extrair(ler_csv(f)):
            todos.setdefault(r["protocolo"], r)
    print("Proposições únicas (todo o arquivo):", len(todos))
    # Só aproveita o período de interesse (novembro e dezembro de 2026)
    DESDE = "01/01/2026"
    todos = {k: v for k, v in todos.items() if v["data"] and v["data"][6:10] + v["data"][3:5] + v["data"][:2] >= "20260101"}
    print("Proposições a partir de", DESDE, ":", len(todos))

    ver = json.load(open(os.path.join(RAIZ, "config", "vereadores.json"), encoding="utf-8"))["vereadores"]
    chaves = {}
    for v in ver:
        for g in [v["nome"]] + v["grafias"]:
            chaves[sem_acento(g)] = v["id"]
    # apelidos que aparecem nas autorias
    extras = {"VEREADOR REPOLHINHO": "repolhinho", "VEREADOR FABIO DOMINGUES": "fabinho",
              "VEREADORA LAURINHA": "laurinha", "VEREADOR GIOVANI BASTOS MORALLES": "giovani-moralles",
              "VEREADOR JULIO CESAR LAMIM": "julio-lamim", "VEREADOR ROVAM CASTRO": "rovam-castro",
              "VEREADOR SALOMAO MORAES": "salomao-moraes", "VEREADOR FILIPE BRANCO": "filipe-branco",
              "VEREADORA PROFESSORA DENISE RODRIGUES MARQUES": "denise-marques",
              "VEREADOR ROGERIO GOMES": "rogerio-gomes", "VEREADOR GAUCHO DOS BAIRROS": "gaucho-dos-bairros",
              "VERGILIO FRANZ SOUZA": "gaucho-dos-bairros"}
    chaves.update(extras)
    mais = {"RUBILAR BORGES TAVARES JUNIOR": "juquinha", "FABIO DE OLIVEIRA DOMINGUES": "fabinho",
            "ANGELO FERNANDO SILVA RIBEIRO": "nando-ribeiro", "MARIA REGINA DA CONCEICAO MORAES": "regininha",
            "ENIO DUARTE FERNANDEZ JUNIOR": "eninho", "NILTON MENDES MACHADO": "nilton-machado",
            "JULIO CESAR LAMIM MARTINS DE OLIVEIRA": "julio-lamim", "ROVAM SIMOES GONCALVES DE CASTRO": "rovam-castro",
            "GIOVANI BASTOS MORALLES": "giovani-moralles", "GLAUBER NUNES PEDROSO": "glauber",
            "LUCIANO DA SILVA FIGUEIREDO": "luka", "JOSE ANTONIO DA SILVA": "repolhinho",
            "LAURA TAIS MACHADO FAGUNDES": "laurinha", "DENISE RODRIGUES MARQUES": "denise-marques",
            "FLAVIO VELEDA MACIEL": "flavio-maciel", "KARINA MELO DA ROCHA": "karina-rocha",
            "KARINA ROCHA": "karina-rocha", "PAULO ROGERIO MATTOS GOMES": "rogerio-gomes"}
    chaves = {limpa(k): v for k, v in {**chaves, **mais}.items()}
    ver.append({"id": "karina-rocha", "nome": "Karina Rocha (até 06/2026)", "partido": "PT", "grafias": []})
    for v in ver:
        if v["id"] == "spotorno":
            v["nome"] = "Luiz Francisco Spotorno (desde 06/2026)"
    contagem_extra = True

    desconhecidos = {}
    props, contagem = [], {v["id"]: {"autor": 0, "tipos": {}} for v in ver}
    for p in todos.values():
        tipo, num, ano = tipo_e_numero(p["documento"])
        autores = []
        for a in re.split(r",\s*", p["autoria"]):
            a = a.strip()
            if not a:
                continue
            k = chaves.get(limpa(a))
            if k:
                autores.append(k)
            else:
                if not re.search(r"SECRETARIA|COMISS|CONSULTORIA|PODER|MESA|CAMARA|AGENDA|ADMINISTRATIVO|CIDADANIA|CONTROLE|JUSTI", limpa(a)):
                    desconhecidos[a] = desconhecidos.get(a, 0) + 1
        d = p["data"][:10]
        iso = f"{d[6:]}-{d[3:5]}-{d[:2]}" if d else ""
        ano_p = int(p["protocolo"][5:])
        item = {"protocolo": p["protocolo"], "tipo": tipo, "numero": num, "ano": ano or ano_p,
                "ementa": p["ementa"], "autores": autores, "autoria_original": p["autoria"],
                "data": iso, "situacao": p["status"], "fonte_url": URL_PORTAL.format(ano=ano_p)}
        props.append(item)
        for a in set(autores):
            contagem[a]["autor"] += 1
            contagem[a]["tipos"][tipo] = contagem[a]["tipos"].get(tipo, 0) + 1

    props.sort(key=lambda x: x["protocolo"], reverse=True)
    os.makedirs(os.path.join(RAIZ, "dados", "processados"), exist_ok=True)
    json.dump(props, open(os.path.join(RAIZ, "dados", "processados", "proposicoes.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("\nAutorias NÃO reconhecidas como vereador (conferir):")
    for a, n in sorted(desconhecidos.items(), key=lambda x: -x[1]):
        print(f"  {n:4d}  {a}")
    print("\nPor vereador:")
    for v in sorted(ver, key=lambda v: -contagem[v["id"]]["autor"]):
        print(f"  {contagem[v['id']]['autor']:4d}  {v['nome']}")

    # Só grava no site se o usuário pedir (--site), para não trocar o exemplo sem querer
    import sys
    if "--site" in sys.argv:
        datas = [p["data"] for p in props if p["data"]]
        pres, tot, votos, n_ses, n_vot, descart, corrig, per_v = ler_sessoes()
        print(f"Sessões lidas: {n_ses}; votações nominais: {n_vot} (descartadas por falta de registro: {descart}); presenças corrigidas por voto registrado: {corrig}")
        radar = {
            "exemplo": False, "parcial": True,
            "gerado_em": datetime.date.today().isoformat(),
            "periodo": f"{min(datas)} a {max(datas)} (ano de 2026; o relatório baixado começa em 18/02)", "legislatura": "2025–2028",
            "fonte": "Portal EPROCLEG da Câmara Municipal de Rio Grande (relatório de processos e páginas das sessões plenárias).",
            "resumo": {"materias": len(props), "sessoes": n_ses, "atas_com_presenca": n_ses, "votacoes_nominais": n_vot},
            "periodo_votos": per_v and f"{per_v[0]} a {per_v[1]} (sessões ordinárias nº 1 a 120)",
            "vereadores": [{"id": v["id"], "nome": v["nome"], "partido": v["partido"],
                            "propostas": contagem[v["id"]]["autor"], "tipos": contagem[v["id"]]["tipos"],
                            "sessoes_presentes": pres.get(v["id"]), "sessoes_total": tot.get(v["id"]), "votos": votos.get(v["id"])}
                           for v in ver if v["id"] in pres],
            "total_sessoes": n_ses, "proposicoes": props[:300],
            "sessoes": resumo_sessoes({v["id"]: v["nome"] for v in ver}),
        }
        json.dump(radar, open(os.path.join(RAIZ, "site", "dados", "radar.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("\nGravado site/dados/radar.json")
        vt, sem_t, ids = todas_votacoes({v["id"]: v["nome"] for v in ver})
        base = "https://cmriogrande.cittatec.com.br/citta/portal-legislativo/sessoes/plenarias/detalhe/"
        json.dump({"gerado_em": datetime.date.today().isoformat(), "links": {k: base + str(v) for k, v in ids.items()},
                   "sem_titulo": sem_t, "votacoes": vt},
                  open(os.path.join(RAIZ, "site", "dados", "votacoes.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        com_t = sum(1 for x in vt if "t" in x)
        print(f"Gravado site/dados/votacoes.json: {len(vt)} votações, {com_t} com título; sessões sem título: {sem_t}")


if __name__ == "__main__":
    main()
