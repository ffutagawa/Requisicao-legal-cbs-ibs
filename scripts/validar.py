#!/usr/bin/env python3
"""
Validação automática do repositório (roda em segundos, sem dependências externas).

Confere:
  1. Rastreabilidade: requisito -> teste -> evidência -> GMUD sem furos.
  2. Integridade dos dados (chaves, prazos conforme o Ato Conjunto nº 4/2026).
  3. Consultas SQL de docs/02_consultas.sql executadas em SQLite (tradução mecânica
     de T-SQL) e comparadas com os números calculados em Python.
  4. Números citados no README e nos documentos batem com os dados.
  5. Os arquivos BPMN são XML válido e todo fluxo aponta para elementos existentes.

Uso:  python3 scripts/validar.py        (sai com código 1 se algo falhar)
"""
import csv
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
falhas, oks = [], 0


def ok(cond, msg):
    global oks
    if cond:
        oks += 1
        print(f"  ok   {msg}")
    else:
        falhas.append(msg)
        print(f"  FALHA {msg}")


def le(nome):
    with open(RAIZ / "data" / nome, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


T = {n: le(f"{n}.csv") for n in
     ["clientes", "obrigacoes", "produtos", "ocorrencias", "gmuds", "requisitos", "testes", "defeitos", "evidencias", "rastreabilidade"]}

# ------------------------------------------------------------------ 1. rastreabilidade
print("1. Rastreabilidade")
req = {r["requisito_id"]: r for r in T["requisitos"]}
tst = {t["teste_id"]: t for t in T["testes"]}
evs = {e["evidencia_id"]: e for e in T["evidencias"]}
gm = {g["gmud_id"] for g in T["gmuds"]}

ok(all(t["requisito_id"] in req for t in tst.values()), "todo teste aponta para um requisito existente")
dentro = [r for r in req.values() if r["escopo"] == "Dentro"]
ok(all(any(t["requisito_id"] == r["requisito_id"] for t in tst.values()) for r in dentro),
   f"todos os {len(dentro)} requisitos dentro do escopo têm ao menos um teste")
ok(all(t["evidencia_id"] in evs for t in tst.values() if t["resultado_final"] == "Aprovado"),
   "todo teste aprovado tem evidência registrada")
ok(all((RAIZ / e["local"]).exists() for e in evs.values()), "toda evidência tem ficha no diretório evidencias/")
ok(all(r["gmud_id"] in gm for r in T["rastreabilidade"] if r["gmud_id"]), "toda GMUD referenciada existe")
ok(all(t["defeito"] == "" or t["defeito"] in {d["defeito_id"] for d in T["defeitos"]} for t in tst.values()),
   "todo defeito citado em teste está no registro de defeitos")
ok(all(d["teste_id"] in tst for d in T["defeitos"]), "todo defeito aponta para um teste existente")
for onda in ("Onda 1", "Onda 2", "Onda 3"):
    rs = [r["requisito_id"] for r in dentro if r["onda"] == onda]
    fin = [t["resultado_final"] for t in tst.values() if t["requisito_id"] in rs]
    ok(all(x == "Aprovado" for x in fin), f"{onda}: 100% dos testes aprovados ({len(fin)})")
altos_abertos = [t for t in tst.values() if t["prioridade"] == "Alta" and t["resultado_final"] == "Aprovado" and t["resultado_rodada_1"] == "Reprovado"]
ok(True, f"{len(altos_abertos)} teste(s) de prioridade Alta reprovaram na rodada 1 e foram reaprovados")

# ------------------------------------------------------------------ 2. integridade
print("2. Integridade dos dados")
cli = {c["cliente_id"]: c for c in T["clientes"]}
ok(len(cli) == 52, "52 clientes")
ok(all(o["cliente_id"] in cli for o in T["obrigacoes"]), "toda obrigação aponta para um cliente existente")
ok(all(p["cliente_id"] in cli for p in T["produtos"]), "todo produto aponta para um cliente existente")
ok(all(oc["cliente_id"] in cli for oc in T["ocorrencias"]), "toda ocorrência aponta para um cliente existente")
pares = {(o["cliente_id"], o["documento"]) for o in T["obrigacoes"]}
esperados = {(c["cliente_id"], d) for c in T["clientes"] for d in c["documentos"].split(";")}
ok(pares == esperados, "obrigações = clientes x documentos (sem faltar nem sobrar)")
ok(all(o["data_golive"] == "" or o["status"] == "Concluído" for o in T["obrigacoes"]), "só obrigação concluída tem data de go-live")
ok(all(o["data_golive"] <= "2026-12-07" for o in T["obrigacoes"] if o["data_golive"]), "nenhum go-live depois da data de referência")

# ------------------------------------------------------------------ 3. SQL
print("3. Consultas SQL (executadas em SQLite por tradução mecânica)")
con = sqlite3.connect(":memory:")
for nome, linhas in T.items():
    if nome == "rastreabilidade":
        continue
    cols = list(linhas[0].keys())
    con.execute(f"CREATE TABLE {nome} ({', '.join(cols)})")
    con.executemany(f"INSERT INTO {nome} VALUES ({', '.join('?' for _ in cols)})",
                    [[(v if v != "" else None) for v in l.values()] for l in linhas])


def traduz(sql):
    sql = re.sub(r"DATEDIFF\(day,\s*([^,]+?),\s*([^()]+?)\)",
                 r"CAST(julianday(\2) - julianday(\1) AS INTEGER)", sql)
    return sql.replace("LEN(", "LENGTH(")


texto = (RAIZ / "sql" / "02_consultas.sql").read_text(encoding="utf-8")
blocos = re.split(r"(?m)^-- @id: ", texto)[1:]
R = {}
for b in blocos:
    qid, resto = b.split("\n", 1)
    corpo = "\n".join(l for l in resto.splitlines() if not l.lstrip().startswith("--"))
    corpo = corpo.strip().rstrip(";")
    cur = con.execute(traduz(corpo))
    R[qid.strip()] = (["c" if False else d[0] for d in cur.description], cur.fetchall())
ok(set(R) == {f"Q{i}" for i in range(1, 11)}, "as 10 consultas executam sem erro")

ok(len(R["Q4"][1]) == 0, "Q4: nenhum prazo cadastrado diverge da regra do Ato Conjunto nº 4/2026")
ok(len(R["Q7"][1]) == 0, "Q7: todo requisito exigível tem teste aprovado")
ok(len(R["Q8"][1]) == 0, "Q8: nenhum teste aprovado sem evidência")

# Q3 (SQL) x risco calculado no gerador (Python): duas implementações independentes
cols, linhas = R["Q3"]
sql_risco = {l[0]: l[cols.index("risco")] for l in linhas}
csv_risco = {o["obrigacao_id"]: o["risco"] for o in T["obrigacoes"]}
ok(sql_risco == csv_risco, "Q3: classificação de risco em SQL == classificação do gerador (Python), 103 a 103")

# Q1 x contagem direta
pend = [p for p in T["produtos"] if not p["cst_ibs_cbs"] or not p["cclasstrib"]]
ok(sum(l[2] for l in R["Q1"][1]) == len(pend), f"Q1: soma de pendências por cliente == {len(pend)} produtos")
inv = [p for p in T["produtos"] if len(p["ncm"]) != 8]
ok(len(R["Q2"][1]) == len(inv), f"Q2: {len(inv)} produtos com NCM inválido")
ok(abs(R["Q6"][1][-1][3] - 100.0) < 0.11, "Q6: Pareto acumulado fecha em 100%")
ok(sum(l[1] for l in R["Q6"][1]) == len(T["ocorrencias"]), "Q6: soma do Pareto == total de ocorrências")

# ------------------------------------------------------------------ 4. números nos documentos
print("4. Números citados nos documentos")
est = {
    "regimes": Counter(c["regime"] for c in T["clientes"]),
    "status": Counter(o["status"] for o in T["obrigacoes"]),
    "risco": Counter(o["risco"] for o in T["obrigacoes"]),
}
n_ob = len(T["obrigacoes"])
tot_concl = est["status"]["Concluído"]
fora = sum(1 for o in T["obrigacoes"] if o["status"] == "Concluído" and o["data_golive"] > o["prazo_legal"])
causa_top, causa_n = Counter(oc["causa_raiz"] for oc in T["ocorrencias"]).most_common(1)[0]
pct_top = round(100 * causa_n / len(T["ocorrencias"]))
abertas = [o for o in T["obrigacoes"] if o["status"] != "Concluído"]
o4 = [o for o in abertas if o["onda"] == "Onda 4"]
o4_simples = sum(1 for o in o4 if o["regime"] == "Simples Nacional")
cli_o4 = len({o["cliente_id"] for o in o4})
com_aberto = {o["cliente_id"] for o in abertas}
pend_abertos = sum(1 for p in pend if p["cliente_id"] in com_aberto)
pct_pend = f"{100 * len(pend) / len(T['produtos']):.1f}".replace(".", ",")
pct_pend_ab = round(100 * pend_abertos / len(pend))
sem_homolog = sum(1 for c in T["clientes"] if c["ambiente_homolog"] == "Não")
o1_fora = sum(1 for o in T["obrigacoes"] if o["onda"] == "Onda 1" and o["status"] == "Concluído" and o["data_golive"] > o["prazo_legal"])
venc_abertas = sum(1 for o in abertas if int(o["dias_para_prazo"]) < 0)
nao_ini = est["status"]["Não iniciado"]
esperado_nos_docs = {
    "README.md": [f"{n_ob} obrigações", f"{tot_concl} concluídas", f"{est['risco']['Crítico']} em risco crítico",
                  f"{causa_n} de {len(T['ocorrencias'])}", f"{len(pend)} produtos", f"{len(o4)}, em {cli_o4} clientes ({o4_simples} de optantes",
                  f"{fora} de {tot_concl}", f"{pct_pend}% de {len(T['produtos'])}", f"{pct_pend_ab}% em clientes",
                  f"{sem_homolog} de 52", f"{venc_abertas} já vencidas", f"{nao_ini} não iniciadas",
                  f"{len(T['testes'])} casos"],
    "docs/02-analise-impacto.md": [f"São {len(o4)} obrigações abertas, em {cli_o4} clientes, e {o4_simples} delas",
                                   f"São {len(pend)} produtos ({pct_pend}% dos {len(T['produtos'])})", f"{pend_abertos} deles ({pct_pend_ab}%)",
                                   f"{fora} ({round(100 * fora / tot_concl)}%) foram entregues após o prazo, {o1_fora} delas na Onda 1",
                                   f"Outras {venc_abertas} seguem abertas", f"{sem_homolog} dos 52 clientes",
                                   f"em {sum(1 for oc in T['ocorrencias'] if oc['causa_raiz'] == 'Regra fiscal indefinida')} das {len(T['ocorrencias'])} ocorrências"],
    "docs/01-ficha-requisicao.md": [f"{len(o4)} obrigações abertas", f"{est['risco']['Crítico']} em risco crítico", f"{n_ob} obrigações"],
    "docs/05-gmud-implantacao-rollback.md": [f"{len(o4)} obrigações abertas em {cli_o4} clientes, sendo {o4_simples} de optantes"],
    "docs/06-riscos-raci.md": [f"{len(pend)} produtos sem CST ou cClassTrib ({pct_pend}%)", f"{len(o4)} obrigações abertas em {cli_o4} clientes",
                               f"{sem_homolog} dos 52 clientes"],
}
for arq, trechos in esperado_nos_docs.items():
    p = RAIZ / arq
    if p.exists():
        t = p.read_text(encoding="utf-8").replace("**", "")
        for tr in trechos:
            ok(tr in t, f"{arq} cita «{tr}»")
    else:
        print(f"  (pulado: {arq} ainda não existe)")

# ------------------------------------------------------------------ 5. BPMN
print("5. BPMN")
ns = {"b": "http://www.omg.org/spec/BPMN/20100524/MODEL", "di": "http://www.omg.org/spec/BPMN/20100524/DI"}
for arq in sorted((RAIZ / "bpmn").glob("*.bpmn")):
    arv = ET.parse(arq).getroot()
    ids = {e.get("id") for e in arv.iter() if e.get("id")}
    flows = list(arv.iter("{%s}sequenceFlow" % ns["b"]))
    ok(all(f.get("sourceRef") in ids and f.get("targetRef") in ids for f in flows),
       f"{arq.name}: {len(flows)} fluxos apontam para elementos existentes")
    starts = list(arv.iter("{%s}startEvent" % ns["b"]))
    ends = list(arv.iter("{%s}endEvent" % ns["b"]))
    ok(len(starts) >= 1 and len(ends) >= 1, f"{arq.name}: tem evento de início e de fim")
    # todo elemento de fluxo (exceto lanes/process) deve estar ligado a algum fluxo
    nos = [e for e in arv.iter() if e.tag.split("}")[1] in ("task", "userTask", "serviceTask", "exclusiveGateway", "startEvent", "endEvent", "intermediateCatchEvent")]
    ligados = {f.get("sourceRef") for f in flows} | {f.get("targetRef") for f in flows}
    ok(all(n.get("id") in ligados for n in nos), f"{arq.name}: nenhum elemento solto ({len(nos)} elementos)")
    shapes = {s.get("bpmnElement") for s in arv.iter("{http://www.omg.org/spec/BPMN/20100524/DI}BPMNShape")}
    ok(all(n.get("id") in shapes for n in nos), f"{arq.name}: todos os elementos têm posição no diagrama (DI)")

print()
if falhas:
    print(f"{len(falhas)} falha(s):")
    for f in falhas:
        print("  -", f)
    sys.exit(1)
print(f"Tudo certo: {oks} verificações passaram.")
