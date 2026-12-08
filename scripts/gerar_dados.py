#!/usr/bin/env python3
"""
Gera TODOS os dados fictícios do projeto a partir de uma única fonte (este script),
para que CSVs, matriz de rastreabilidade, plano de testes e painel nunca divirjam.

Uso:  python3 scripts/gerar_dados.py
Saída: data/*.csv, docs/03-matriz-rastreabilidade.md, docs/04-plano-testes.md,
       dashboard/dados.json  (consumido pelo painel)

Todos os dados são FICTÍCIOS. Datas de obrigatoriedade seguem o Ato Conjunto
RFB/CGIBS nº 4/2026 (consulta em 2026-12-07). Veja docs/08-fontes-e-limitacoes.md.
"""
import csv
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REF = date(2026, 12, 7)  # data de referência (snapshot) do painel
rng = random.Random(2026)


def d(s):
    return date.fromisoformat(s)


# ---------------------------------------------------------------- cronograma
# Fonte: Ato Conjunto RFB/CGIBS nº 4, de 30/07/2026 (documentos x início)
PRAZO_DOC = {
    "NF-e": "2026-08-03",
    "NFC-e": "2026-08-03",
    "CT-e": "2026-08-03",
    "MDF-e": "2026-08-03",
    "NFS-e": "2026-10-01",                 # serviços gerais (exceto específicos)
    "NFS-e locação/cessão": "2026-12-01",  # serviços específicos
    "NF-e monofásica": "2027-01-01",       # combustíveis
    "NF-e importação": "2027-01-01",
}
PRAZO_SIMPLES = "2027-01-01"  # todos os documentos do Simples Nacional
ONDA_POR_PRAZO = {
    "2026-08-03": "Onda 1",
    "2026-10-01": "Onda 2",
    "2026-12-01": "Onda 3",
    "2027-01-01": "Onda 4",
}

# ---------------------------------------------------------------- clientes
SEGMENTOS = [
    # nome, qtde, documentos, pesos de regime (Real, Presumido, Simples)
    ("Supermercado", 9, ["NF-e", "NFC-e"], (3, 3, 3)),
    ("Atacado", 6, ["NF-e", "MDF-e"], (3, 3, 1)),
    ("Farmácia", 6, ["NF-e", "NFC-e"], (2, 3, 3)),
    ("Material de Construção", 6, ["NF-e", "NFC-e"], (2, 3, 3)),
    ("Autopeças", 5, ["NF-e", "NFC-e", "NF-e importação"], (2, 2, 2)),
    ("Transportadora", 4, ["CT-e", "MDF-e"], (2, 2, 1)),
    ("Prestador de Serviços", 6, ["NFS-e"], (1, 3, 3)),
    ("Posto de Combustível", 4, ["NFC-e", "NF-e monofásica"], (1, 2, 2)),
    ("Vestuário", 6, ["NF-e", "NFC-e"], (1, 3, 3)),
]
REGIMES = ["Lucro Real", "Lucro Presumido", "Simples Nacional"]
UFS = ["SP", "SP", "SP", "MG", "PR", "RS", "RJ", "SC", "BA", "GO"]

clientes = []
n = 0
for seg, qtd, docs, pesos in SEGMENTOS:
    for i in range(1, qtd + 1):
        n += 1
        regime = rng.choices(REGIMES, weights=pesos)[0]
        meus_docs = list(docs)
        # alguns prestadores têm serviço específico (locação/cessão), só fora do Simples
        if seg == "Prestador de Serviços" and regime != "Simples Nacional" and i <= 2:
            meus_docs = ["NFS-e locação/cessão"]
        clientes.append({
            "cliente_id": f"C{n:03d}",
            "nome": f"{seg} {i:02d}",
            "segmento": seg,
            "regime": regime,
            "uf": rng.choice(UFS),
            "versao_erp": rng.choice(["8.3", "8.4", "8.4", "8.5"]),
            "ambiente_homolog": rng.choices(["Sim", "Não"], weights=(8, 2))[0],
            "documentos": ";".join(meus_docs),
        })

# ---------------------------------------------------------------- obrigações
CAUSAS_ATRASO = [
    "Cadastro de produto sem cClassTrib",
    "Regra tributária sem definição da área Fiscal",
    "Leiaute atualizado durante o desenvolvimento",
    "Homologação do cliente lenta",
    "Ambiente de homologação indisponível",
]
PESOS_ATRASO = (38, 20, 16, 16, 10)

obrigacoes = []
for c in clientes:
    for doc in c["documentos"].split(";"):
        prazo = PRAZO_SIMPLES if c["regime"] == "Simples Nacional" else PRAZO_DOC[doc]
        p = d(prazo)
        golive, status, causa = "", "", ""
        if p <= d("2026-12-01"):
            if rng.random() < 0.90:
                status = "Concluído"
                if rng.random() < 0.22:  # entregue após o prazo
                    gl = p + timedelta(days=rng.randint(1, 28))
                    causa = rng.choices(CAUSAS_ATRASO, weights=PESOS_ATRASO)[0]
                else:
                    gl = p - timedelta(days=rng.randint(3, 45))
                if gl > REF:
                    gl = REF - timedelta(days=rng.randint(1, 5))
                golive = gl.isoformat()
            else:
                status = "Em homologação"
                causa = rng.choices(CAUSAS_ATRASO, weights=PESOS_ATRASO)[0]
        else:
            r = rng.random()
            if r < 0.22:
                status = "Concluído"
                golive = (d("2026-10-20") + timedelta(days=rng.randint(0, 40))).isoformat()
            elif r < 0.52:
                status = "Em homologação"
            elif r < 0.80:
                status = "Em desenvolvimento"
            else:
                status = "Não iniciado"
        obrigacoes.append({
            "obrigacao_id": f"OB{len(obrigacoes) + 1:03d}",
            "cliente_id": c["cliente_id"],
            "documento": doc,
            "regime": c["regime"],
            "prazo_legal": prazo,
            "onda": ONDA_POR_PRAZO[prazo],
            "status": status,
            "data_golive": golive,
            "causa_atraso": causa,
        })


def classificar(o):
    """Regra de risco (documentada em docs/02-analise-impacto.md)."""
    if o["status"] == "Concluído":
        return "Concluído"
    dias = (d(o["prazo_legal"]) - REF).days
    if dias < 0:
        return "Crítico"
    if o["status"] == "Não iniciado" and dias <= 45:
        return "Crítico"
    if o["status"] == "Em desenvolvimento" and dias <= 30:
        return "Alto"
    if o["status"] == "Em homologação":
        return "Médio"
    return "Médio"


for o in obrigacoes:
    o["dias_para_prazo"] = (d(o["prazo_legal"]) - REF).days
    o["risco"] = classificar(o)
    o["atrasada"] = (
        "Sim" if o["status"] == "Concluído" and o["data_golive"] and d(o["data_golive"]) > d(o["prazo_legal"])
        else "Sim" if o["status"] != "Concluído" and o["dias_para_prazo"] < 0
        else "Não"
    )

# ---------------------------------------------------------------- produtos
CATEGORIAS = {
    "Supermercado": [("Bebidas", "22021000"), ("Mercearia", "19059090"), ("Laticínios", "04061010"), ("Limpeza", "34022000"), ("Higiene", "33049990")],
    "Atacado": [("Bebidas", "22021000"), ("Mercearia", "19059090"), ("Limpeza", "34022000")],
    "Farmácia": [("Medicamento", "30049099"), ("Higiene", "33049990"), ("Cosmético", "33049990")],
    "Material de Construção": [("Cimento", "25232990"), ("Tinta", "32091010"), ("Ferramenta", "82054000")],
    "Autopeças": [("Filtro", "84212300"), ("Freio", "87083090"), ("Pneu", "40111000")],
    "Posto de Combustível": [("Combustível", "27101259"), ("Conveniência", "22021000")],
    "Vestuário": [("Camiseta", "61091000"), ("Calçado", "64039990")],
}
CLASSIF = [("000", "000001"), ("200", "200001"), ("410", "410001")]  # ILUSTRATIVOS

abertos = {o["cliente_id"] for o in obrigacoes if o["status"] != "Concluído"}
produtos = []
for c in clientes:
    cats = CATEGORIAS.get(c["segmento"])
    if not cats:
        continue
    p_falha = 0.16 if c["cliente_id"] in abertos else 0.03
    for k in range(1, 13):
        cat, ncm = rng.choice(cats)
        cst, ccl = rng.choice(CLASSIF)
        if rng.random() < p_falha:
            cst, ccl = (("", "") if rng.random() < 0.5 else (cst, ""))
        if rng.random() < p_falha / 3:
            ncm = ncm[:7]  # NCM inválido (7 dígitos)
        produtos.append({
            "produto_id": f"P{len(produtos) + 1:04d}",
            "cliente_id": c["cliente_id"],
            "descricao": f"{cat} {k:02d} (fictício)",
            "ncm": ncm,
            "cst_ibs_cbs": cst,
            "cclasstrib": ccl,
            "revisado_fiscal": "S" if (cst and ccl) and rng.random() < 0.9 else "N",
        })

# ---------------------------------------------------------------- ocorrências
CAUSAS_OC = [
    ("Cadastro de produto incompleto", 38),
    ("Parametrização de regime incorreta", 18),
    ("Leiaute desatualizado", 14),
    ("Regra fiscal indefinida", 12),
    ("Dado de destinatário inconsistente", 10),
    ("Outros", 8),
]
ocorrencias = []
for i in range(1, 97):
    c = rng.choice(clientes)
    doc = rng.choice(c["documentos"].split(";"))
    dt = d("2026-08-03") + timedelta(days=rng.randint(0, (REF - d("2026-08-03")).days))
    causa = rng.choices([x[0] for x in CAUSAS_OC], weights=[x[1] for x in CAUSAS_OC])[0]
    tipo = rng.choices(["Incidente", "Requisição"], weights=(80, 20))[0]
    resolvida = rng.random() < 0.93 or (REF - dt).days > 20
    ocorrencias.append({
        "ocorrencia_id": f"OC{i:03d}",
        "data": dt.isoformat(),
        "cliente_id": c["cliente_id"],
        "documento": doc,
        "tipo": tipo,
        "causa_raiz": causa,
        "status": "Resolvido" if resolvida else "Em andamento",
        "horas_resolucao": round(rng.lognormvariate(1.4, 0.7), 1) if resolvida else "",
    })

# ---------------------------------------------------------------- GMUDs
gmuds = [
    ("GMUD-2026-031", "Onda 1", "Campos IBS/CBS em NF-e/NFC-e/CT-e/MDF-e e pré-validação interna", "Normal", "2026-07-25", "2026-07-25", "Sucesso", "8.5"),
    ("GMUD-2026-034", "Onda 1", "Correção da ordem dos grupos no XML (defeito DEF-03)", "Emergencial", "2026-07-31", "2026-07-31", "Sucesso", "8.5.1"),
    ("GMUD-2026-052", "Onda 2", "Campos IBS/CBS na NFS-e (serviços gerais)", "Normal", "2026-09-26", "2026-09-26", "Sucesso com ressalvas", "8.6"),
    ("GMUD-2026-055", "Onda 2", "Ajuste de arredondamento IBS/CBS na NFS-e", "Normal", "2026-10-10", "2026-10-10", "Rollback", "8.6.1"),
    ("GMUD-2026-057", "Onda 2", "Reaplicação do ajuste de arredondamento (após correção)", "Normal", "2026-10-17", "2026-10-17", "Sucesso", "8.6.2"),
    ("GMUD-2026-071", "Onda 3", "NFS-e de locação/cessão (serviço específico)", "Normal", "2026-11-28", "2026-11-28", "Sucesso", "8.7"),
    ("GMUD-2026-078", "Onda 4", "Simples Nacional, NF-e de importação e monofásica (combustíveis)", "Normal", "2026-12-19", "", "Planejada", "8.8"),
]
gmuds = [dict(zip(["gmud_id", "onda", "descricao", "tipo", "data_planejada", "data_execucao", "resultado", "versao_erp"], g)) for g in gmuds]
GM = {"Onda 1": "GMUD-2026-031", "Onda 2": "GMUD-2026-052", "Onda 3": "GMUD-2026-071", "Onda 4": "GMUD-2026-078"}

# ---------------------------------------------------------------- requisitos
# (id, título, descrição, origem, fonte, prazo, onda, prioridade, módulo, escopo)
LC = "LC 214/2025"
ATO = "Ato Conjunto RFB/CGIBS nº 4/2026"
REQ = [
    ("RQ-01", "Parametrizar alíquotas de teste de 2026", "CBS 0,9% e IBS 0,1% parametrizáveis por vigência; sem recolhimento efetivo para quem cumpre as obrigações acessórias.", "Norma", f"{LC} arts. 343, 346 e 348 §1º", "2026-08-03", "Onda 1", "Alta", "Fiscal"),
    ("RQ-02", "Informar IBS/CBS em NF-e e NFC-e", "Emitir o grupo IBSCBS conforme leiaute vigente para operações do regime regular.", "Norma", f"{ATO}; Decreto 12.955/2026 art. 112; Res. CGIBS 06/2026 art. 112", "2026-08-03", "Onda 1", "Alta", "Faturamento"),
    ("RQ-03", "Cadastro de produto com CST IBS/CBS e cClassTrib", "Campos obrigatórios no cadastro de produto, com validação de preenchimento e de NCM com 8 dígitos.", "Norma", "Leiaute NF-e/NFC-e (nota SEFAZ-ES de 07/04/2026)", "2026-08-03", "Onda 1", "Alta", "Cadastros"),
    ("RQ-04", "Adequar CT-e e CT-e OS", "Campos de IBS/CBS no conhecimento de transporte.", "Norma", ATO, "2026-08-03", "Onda 1", "Alta", "Transporte"),
    ("RQ-05", "Adequar MDF-e", "Campos de IBS/CBS no manifesto eletrônico, conforme leiaute publicado.", "Norma", ATO, "2026-08-03", "Onda 1", "Média", "Transporte"),
    ("RQ-06", "Adequar NFS-e (serviços gerais)", "Campos de IBS/CBS na NFS-e, exceto serviços específicos.", "Norma", ATO, "2026-10-01", "Onda 2", "Alta", "Serviços"),
    ("RQ-07", "Adequar NFS-e de locação e cessão", "NFS-e para locações e cessões onerosas de bens móveis e imóveis.", "Norma", ATO, "2026-12-01", "Onda 3", "Média", "Serviços"),
    ("RQ-08", "Documentos do Simples Nacional", "Informar IBS/CBS nos documentos de optantes a partir de 01/01/2027; em 2026 sem alíquotas para optantes.", "Norma", f"{ATO}; {LC} art. 348, III, c", "2027-01-01", "Onda 4", "Alta", "Fiscal"),
    ("RQ-09", "NF-e com tributação monofásica", "Combustíveis: regras atuais mantidas até o fim de 2026; novo tratamento em 01/01/2027.", "Norma", ATO, "2027-01-01", "Onda 4", "Média", "Fiscal"),
    ("RQ-10", "NF-e na importação", "Campos de IBS/CBS na NF-e de importação, com vínculo à Duimp.", "Norma", ATO, "2027-01-01", "Onda 4", "Média", "Importação"),
    ("RQ-11", "Apoio à DeRE (eventos)", "Geração dos eventos da DeRE. Fora do escopo desta entrega (backlog).", "Norma", f"{ATO} (1ª fase 01/10/2026; 2ª 15/11/2026; 3ª 01/01/2027)", "2026-10-01", "Backlog", "Baixa", "Fiscal"),
    ("RQ-12", "Pré-validação interna antes da transmissão", "Bloquear a transmissão sem grupo IBSCBS, CST, cClassTrib ou NCM válidos. Controle preventivo: a rejeição automática da SEFAZ foi postergada sem nova data.", "Interno", "COBIT 2019 BAI06; ISO/IEC 27001:2022 A.8.32", "2026-07-25", "Onda 1", "Alta", "Faturamento"),
    ("RQ-13", "Trilha de auditoria da parametrização fiscal", "Registrar quem alterou alíquota, vigência e classificação, quando e com qual GMUD.", "Interno", "COBIT 2019 BAI06 e MEA03; ISO/IEC 27001:2022 A.8.15", "2026-07-25", "Onda 1", "Alta", "Fiscal"),
    ("RQ-14", "Coerência em devoluções e notas complementares", "Devolução, nota complementar e ajuste mantêm coerência com o documento de origem (a confirmar no leiaute vigente).", "Interno", "Derivado do leiaute; validar com a área Fiscal", "2026-08-03", "Onda 1", "Alta", "Faturamento"),
    ("RQ-15", "Comunicação e orientação aos clientes", "Guia de cadastro, janela de homologação e canal de dúvidas por onda.", "Interno", "ITIL 4 – Service Request Management", "2026-07-20", "Onda 1", "Média", "Sustentação"),
    ("RQ-16", "Monitoramento legislativo e reavaliação do cronograma", "Gatilho de reanálise quando houver novo ato, nota técnica ou adiamento.", "Interno", "COBIT 2019 MEA03", "2026-07-20", "Onda 1", "Alta", "Governança"),
    ("RQ-17", "Plano de rollback testado antes de cada onda", "Rollback ensaiado em homologação, com critério de acionamento e responsável.", "Interno", "COBIT 2019 BAI06; ITIL 4 – Change Enablement", "2026-07-20", "Onda 1", "Alta", "Governança"),
]
requisitos = [dict(zip(["requisito_id", "titulo", "descricao", "origem", "fonte", "prazo", "onda", "prioridade", "modulo"], r)) for r in REQ]
for r in requisitos:
    r["escopo"] = "Fora (backlog)" if r["onda"] == "Backlog" else "Dentro"

# ---------------------------------------------------------------- testes
# (id, requisito, cenário, documento, regime, resultado esperado, prioridade, defeito rodada 1)
T = [
    ("RQ-01", "Alíquota de teste vigente em 2026", "NF-e", "Lucro Presumido", "CBS 0,9% e IBS 0,1% aplicadas; valor não recolhido", "Alta", ""),
    ("RQ-01", "Alíquota fora da vigência não é aplicada", "NF-e", "Lucro Real", "Parametrização rejeita vigência inicial no passado sem GMUD", "Média", ""),
    ("RQ-02", "NF-e de venda com grupo IBSCBS completo", "NF-e", "Lucro Real", "XML contém grupo IBSCBS; autorizada em homologação", "Alta", ""),
    ("RQ-02", "NFC-e de varejo com grupo IBSCBS", "NFC-e", "Lucro Presumido", "XML contém grupo IBSCBS; autorizada em homologação", "Alta", ""),
    ("RQ-02", "Ordem dos grupos no XML", "NF-e", "Lucro Real", "Schema validado sem erro de ordem de grupos", "Alta", "DEF-03"),
    ("RQ-03", "Produto sem cClassTrib é bloqueado", "NF-e", "Lucro Presumido", "Cadastro não grava; mensagem orienta o preenchimento", "Alta", ""),
    ("RQ-03", "NCM com 7 dígitos é bloqueado", "NF-e", "Lucro Real", "Cadastro não grava; mensagem indica NCM inválido", "Média", ""),
    ("RQ-03", "Carga em lote de classificação tributária", "NF-e", "Lucro Presumido", "Itens válidos importados; inválidos listados em relatório", "Média", "DEF-01"),
    ("RQ-04", "CT-e de frete com campos de IBS/CBS", "CT-e", "Lucro Real", "XML válido e autorizado em homologação", "Alta", ""),
    ("RQ-04", "CT-e OS com campos de IBS/CBS", "CT-e", "Lucro Presumido", "XML válido e autorizado em homologação", "Média", ""),
    ("RQ-05", "MDF-e com documentos vinculados", "MDF-e", "Lucro Real", "Manifesto autorizado e encerrado sem divergência", "Média", ""),
    ("RQ-06", "NFS-e de serviço geral", "NFS-e", "Lucro Presumido", "Campos de IBS/CBS preenchidos e nota autorizada", "Alta", ""),
    ("RQ-06", "Arredondamento de IBS/CBS na NFS-e", "NFS-e", "Lucro Presumido", "Soma dos itens igual ao total do documento", "Alta", "DEF-04"),
    ("RQ-07", "NFS-e de locação de bem móvel", "NFS-e locação/cessão", "Lucro Real", "Documento autorizado com campos específicos", "Média", ""),
    ("RQ-07", "NFS-e de cessão de imóvel", "NFS-e locação/cessão", "Lucro Presumido", "Documento autorizado com campos específicos", "Média", ""),
    ("RQ-08", "Optante do Simples não calcula alíquota em 2026", "NF-e", "Simples Nacional", "Nenhuma alíquota aplicada antes de 01/01/2027", "Alta", ""),
    ("RQ-08", "Optante do Simples emite com campos em 2027", "NFC-e", "Simples Nacional", "Documento com campos de IBS/CBS a partir da vigência", "Alta", ""),
    ("RQ-08", "Troca de regime durante a vigência", "NF-e", "Simples Nacional", "Parametrização usa o regime da data de emissão", "Média", ""),
    ("RQ-09", "NF-e de combustível mantém regra atual até 31/12/2026", "NF-e monofásica", "Lucro Presumido", "Cálculo atual preservado até a virada", "Alta", ""),
    ("RQ-09", "NF-e de combustível com novo tratamento em 2027", "NF-e monofásica", "Lucro Presumido", "Campos monofásicos preenchidos conforme leiaute", "Média", ""),
    ("RQ-10", "NF-e de importação com vínculo à Duimp", "NF-e importação", "Lucro Real", "Documento referencia a Duimp e passa na validação", "Média", ""),
    ("RQ-12", "Bloqueio sem grupo IBSCBS", "NF-e", "Lucro Real", "Transmissão bloqueada antes de ir à SEFAZ", "Alta", ""),
    ("RQ-12", "Bloqueio com CST ausente", "NFC-e", "Lucro Presumido", "Transmissão bloqueada; mensagem indica o item", "Alta", ""),
    ("RQ-12", "Documento válido não é bloqueado", "NF-e", "Lucro Real", "Transmissão liberada; sem falso positivo", "Alta", ""),
    ("RQ-13", "Alteração de alíquota gera trilha", "NF-e", "Lucro Real", "Registro com usuário, data, valor anterior e GMUD", "Alta", ""),
    ("RQ-13", "Trilha não pode ser editada", "NF-e", "Lucro Real", "Registro é somente leitura para usuários de negócio", "Alta", ""),
    ("RQ-14", "Devolução total de venda", "NF-e", "Lucro Presumido", "Valores de IBS/CBS espelham a nota de origem", "Alta", "DEF-02"),
    ("RQ-14", "Nota complementar de valor", "NF-e", "Lucro Real", "Complemento calcula só a diferença", "Média", ""),
    ("RQ-15", "Guia de cadastro publicado e validado", "NF-e", "Lucro Presumido", "Cliente piloto executa o guia sem apoio", "Média", ""),
    ("RQ-16", "Reavaliação após novo ato", "NF-e", "Lucro Real", "Mudança de data gera nova análise de impacto registrada", "Média", ""),
    ("RQ-17", "Rollback ensaiado em homologação", "NF-e", "Lucro Real", "Versão anterior restaurada em até o tempo previsto", "Alta", ""),
    ("RQ-17", "Rollback preserva dados de documentos emitidos", "NF-e", "Lucro Presumido", "Nenhum documento autorizado é perdido ou alterado", "Alta", ""),
]
onda_req = {r["requisito_id"]: r["onda"] for r in requisitos}
testes, evidencias = [], []
for i, (rq, cen, doc, reg, esp, pri, defeito) in enumerate(T, 1):
    onda = onda_req[rq]
    tid = f"TC-{i:03d}"
    if onda == "Onda 4":
        r1 = "Pendente"
        n_onda4 = sum(1 for x in testes if onda_req[x["requisito_id"]] == "Onda 4")
        final = "Em execução" if n_onda4 < 3 else "Planejado"  # os 3 primeiros já iniciados
        dt = ""
    else:
        base = {"Onda 1": "2026-07-14", "Onda 2": "2026-09-14", "Onda 3": "2026-11-16"}[onda]
        dt = (d(base) + timedelta(days=rng.randint(0, 6))).isoformat()
        r1 = "Reprovado" if defeito else "Aprovado"
        final = "Aprovado"
    ev = ""
    if final == "Aprovado":
        ev = f"EV-{len(evidencias) + 1:03d}"
        evidencias.append({
            "evidencia_id": ev, "teste_id": tid, "tipo": "Captura de tela + XML de homologação (fictício)",
            "data": dt, "responsavel": rng.choice(["Homologação", "Fiscal"]),
            "local": f"evidencias/{ev}_{tid}.md",
        })
    testes.append({
        "teste_id": tid, "requisito_id": rq, "cenario": cen, "documento": doc, "regime": reg,
        "resultado_esperado": esp, "prioridade": pri, "data_execucao": dt,
        "resultado_rodada_1": r1, "defeito": defeito, "resultado_final": final, "evidencia_id": ev,
    })
defeitos = [
    ("DEF-01", "Carga em lote ignorava itens sem cClassTrib em vez de listá-los", "TC-008", "Média", "Corrigido na Onda 1"),
    ("DEF-02", "Devolução recalculava IBS/CBS com alíquota vigente, não a da nota de origem", "TC-027", "Alta", "Corrigido na Onda 1"),
    ("DEF-03", "Grupo IBSCBS gerado fora da ordem do schema em NF-e com desconto", "TC-005", "Alta", "Corrigido por GMUD emergencial (GMUD-2026-034)"),
    ("DEF-04", "Arredondamento por item divergia do total na NFS-e", "TC-013", "Alta", "Corrigido na Onda 2 (rollback da GMUD-2026-055 e reaplicação na GMUD-2026-057)"),
]
defeitos = [dict(zip(["defeito_id", "descricao", "teste_id", "severidade", "tratamento"], x)) for x in defeitos]

# ---------------------------------------------------------------- rastreabilidade
rastro = []
for r in requisitos:
    tcs = [t for t in testes if t["requisito_id"] == r["requisito_id"]]
    evs = [t["evidencia_id"] for t in tcs if t["evidencia_id"]]
    rastro.append({
        "requisito_id": r["requisito_id"], "fonte": r["fonte"], "onda": r["onda"],
        "testes": ";".join(t["teste_id"] for t in tcs), "evidencias": ";".join(evs),
        "gmud_id": GM.get(r["onda"], ""),
    })


# ---------------------------------------------------------------- escrita
def grava(nome, linhas, campos=None):
    p = RAIZ / "data" / nome
    campos = campos or list(linhas[0].keys())
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)


grava("clientes.csv", clientes)
grava("obrigacoes.csv", obrigacoes)
grava("produtos.csv", produtos)
grava("ocorrencias.csv", ocorrencias)
grava("gmuds.csv", gmuds)
grava("requisitos.csv", requisitos)
grava("testes.csv", testes)
grava("defeitos.csv", defeitos)
grava("evidencias.csv", evidencias)
grava("rastreabilidade.csv", rastro)

# ----- docs/03 matriz (gerada)
def md_tab(cabs, linhas):
    out = ["| " + " | ".join(cabs) + " |", "|" + "|".join("---" for _ in cabs) + "|"]
    for l in linhas:
        out.append("| " + " | ".join(str(x).replace("|", "/") for x in l) + " |")
    return "\n".join(out)


def data_br(s):
    return d(s).strftime("%d/%m/%Y") if s else "—"


matriz = md_tab(
    ["Requisito", "Título", "Origem", "Fonte", "Prazo", "Onda", "Testes", "GMUD"],
    [
        [r["requisito_id"], r["titulo"], r["origem"], r["fonte"], data_br(r["prazo"]), r["onda"],
         next(x["testes"] for x in rastro if x["requisito_id"] == r["requisito_id"]).replace(";", ", ") or "—",
         GM.get(r["onda"], "—")]
        for r in requisitos
    ],
)
(RAIZ / "docs" / "03-matriz-rastreabilidade.md").write_text(
    f"""# 03 · Matriz de rastreabilidade

> **Arquivo gerado** por `scripts/gerar_dados.py`. Não edite à mão: altere o script e gere de novo.

Cada linha liga a **norma** (ou controle interno) ao **requisito**, aos **testes** que o comprovam e à **GMUD** que o implanta.
A cobertura é verificada automaticamente por `scripts/validar.py` (todo requisito dentro do escopo precisa de ao menos um teste;
todo teste concluído precisa de evidência).

{matriz}

**Leitura rápida**
- Requisitos de origem **Norma** vêm do Ato Conjunto RFB/CGIBS nº 4/2026, do Decreto 12.955/2026, da Resolução CGIBS 06/2026 e da LC 214/2025.
- Requisitos **Interno** são controles que a sustentação decidiu criar para reduzir risco (mapeados a COBIT 2019, ISO/IEC 27001 e ITIL 4).
- `RQ-11` está em **backlog** e não entra na cobertura.
- Os artigos da LC 214/2025 citados foram conferidos em fonte secundária (veja `08-fontes-e-limitacoes.md`); confirme no texto oficial antes de usar fora de um portfólio.
""",
    encoding="utf-8",
)

# ----- docs/04 plano de testes (gerado)
tabela_testes = md_tab(
    ["ID", "Req.", "Cenário", "Documento", "Regime", "Resultado esperado", "Prior.", "Rodada 1", "Final", "Evid."],
    [[t["teste_id"], t["requisito_id"], t["cenario"], t["documento"], t["regime"], t["resultado_esperado"],
      t["prioridade"], t["resultado_rodada_1"], t["resultado_final"], t["evidencia_id"] or "—"] for t in testes],
)
tabela_def = md_tab(
    ["ID", "Descrição", "Teste", "Severidade", "Tratamento"],
    [[x["defeito_id"], x["descricao"], x["teste_id"], x["severidade"], x["tratamento"]] for x in defeitos],
)
cont = Counter(t["resultado_final"] for t in testes)
(RAIZ / "docs" / "04-plano-testes.md").write_text(
    f"""# 04 · Plano e resultados de testes

> **Arquivo gerado** por `scripts/gerar_dados.py`. Resultados **fictícios**, usados para demonstrar o processo.

## Estratégia
- **Ambiente:** homologação com cadastro fiscal representativo (ver `RQ-12` e `RQ-03`).
- **Quem executa:** Homologação (QA) executa; a área Fiscal valida o resultado esperado.
- **Cobertura:** todo requisito dentro do escopo tem ao menos um teste; a maioria dos requisitos de prioridade Alta tem mais de um cenário.
- **Critério de aceite da onda:** 100% dos testes de prioridade Alta aprovados e nenhum defeito de severidade Alta aberto.
- **Evidência:** cada teste aprovado tem um registro em `data/evidencias.csv` e uma ficha em `evidencias/`.

## Resultado consolidado (referência {data_br(REF.isoformat())})
- {len(testes)} testes planejados · {cont['Aprovado']} aprovados · {cont['Em execução']} em execução · {cont['Planejado']} planejados (Onda 4).

## Casos de teste
{tabela_testes}

## Defeitos encontrados na Rodada 1
{tabela_def}
""",
    encoding="utf-8",
)

# ----- fichas de evidência (modelo preenchido, fictício)
for e in evidencias:
    t = next(x for x in testes if x["teste_id"] == e["teste_id"])
    (RAIZ / e["local"]).write_text(
        f"""# {e['evidencia_id']} · {t['teste_id']}

> Ficha de evidência **fictícia** (modelo). Em um caso real, anexe aqui captura de tela, XML autorizado e protocolo.

| Campo | Valor |
|---|---|
| Requisito | {t['requisito_id']} |
| Cenário | {t['cenario']} |
| Documento / regime | {t['documento']} / {t['regime']} |
| Resultado esperado | {t['resultado_esperado']} |
| Resultado obtido | {t['resultado_final']} |
| Data de execução | {data_br(e['data'])} |
| Executor | {e['responsavel']} |
| Anexos | _(captura de tela e XML de homologação — fictícios)_ |
""",
        encoding="utf-8",
    )

# ----- dados do painel
resumo = {
    "referencia": REF.isoformat(),
    "clientes": clientes,
    "obrigacoes": obrigacoes,
    "ocorrencias": ocorrencias,
    "testes": [{k: t[k] for k in ("teste_id", "requisito_id", "resultado_final")} for t in testes],
    "requisitos": [{k: r[k] for k in ("requisito_id", "onda", "escopo")} for r in requisitos],
}
(RAIZ / "dashboard" / "dados.json").write_text(json.dumps(resumo, ensure_ascii=False), encoding="utf-8")

# estatísticas para os documentos
est = {
    "n_clientes": len(clientes),
    "regimes": Counter(c["regime"] for c in clientes),
    "n_obrigacoes": len(obrigacoes),
    "status": Counter(o["status"] for o in obrigacoes),
    "risco": Counter(o["risco"] for o in obrigacoes),
    "por_onda": {w: Counter(o["status"] for o in obrigacoes if o["onda"] == w) for w in ONDA_POR_PRAZO.values()},
    "atrasadas": sum(1 for o in obrigacoes if o["atrasada"] == "Sim"),
    "causas_atraso": Counter(o["causa_atraso"] for o in obrigacoes if o["causa_atraso"]),
    "ocorrencias_causa": Counter(o["causa_raiz"] for o in ocorrencias),
    "produtos": len(produtos),
    "prod_sem_ccl": sum(1 for p in produtos if not p["cclasstrib"]),
    "prod_sem_cst": sum(1 for p in produtos if not p["cst_ibs_cbs"]),
    "prod_ncm_inv": sum(1 for p in produtos if len(p["ncm"]) != 8),
    "testes": cont,
}
print(json.dumps(est, ensure_ascii=False, indent=1, default=dict))


# ---------------------------------------------------------------- docs/02: blocos AUTO
def preenche(arquivo, nome, conteudo):
    p = RAIZ / "docs" / arquivo
    t = p.read_text(encoding="utf-8")
    ini, fim = f"<!-- AUTO:{nome} -->", "<!-- /AUTO -->"
    a = t.index(ini) + len(ini)
    b = t.index(fim, a)
    p.write_text(t[:a] + "\n" + conteudo + "\n" + t[b:], encoding="utf-8")


ordem_docs = ["NF-e", "NFC-e", "CT-e", "MDF-e", "NFS-e", "NFS-e locação/cessão", "NF-e monofásica", "NF-e importação"]
linhas = []
for doc in ordem_docs:
    xs = [o for o in obrigacoes if o["documento"] == doc]
    linhas.append([doc, data_br(PRAZO_DOC[doc]),
                   sum(1 for o in xs if o["regime"] == "Lucro Real"),
                   sum(1 for o in xs if o["regime"] == "Lucro Presumido"),
                   sum(1 for o in xs if o["regime"] == "Simples Nacional"), len(xs)])
linhas.append(["**Total**", "", *[sum(l[i] for l in linhas) for i in range(2, 6)]])
preenche("02-analise-impacto.md", "doc_regime",
         md_tab(["Documento", "Prazo (demais regimes)", "Lucro Real", "Lucro Presumido", "Simples Nacional (prazo 01/01/2027)", "Total"], linhas))

linhas = []
for w, pz in [("Onda 1", "2026-08-03"), ("Onda 2", "2026-10-01"), ("Onda 3", "2026-12-01"), ("Onda 4", "2027-01-01")]:
    xs = [o for o in obrigacoes if o["onda"] == w]
    c = Counter(o["status"] for o in xs)
    abertos_w = {o["cliente_id"] for o in xs if o["status"] != "Concluído"}
    linhas.append([w, data_br(pz), len(xs), c["Concluído"], c["Em homologação"], c["Em desenvolvimento"], c["Não iniciado"], len(abertos_w)])
linhas.append(["**Total**", "", *[sum(l[i] for l in linhas) for i in range(2, 7)], len({o["cliente_id"] for o in obrigacoes if o["status"] != "Concluído"})])
preenche("02-analise-impacto.md", "onda",
         md_tab(["Onda", "Prazo", "Obrigações", "Concluídas", "Em homologação", "Em desenvolvimento", "Não iniciado", "Clientes com item aberto"], linhas)
         + f"\n\nPosição em {data_br(REF.isoformat())}. A linha de total de clientes conta cada cliente uma só vez.")

rc = Counter(o["risco"] for o in obrigacoes)
preenche("02-analise-impacto.md", "risco",
         md_tab(["Risco", "Obrigações"], [[k, rc[k]] for k in ["Crítico", "Alto", "Médio", "Concluído"]]))
