#!/usr/bin/env python3
"""
Gera os diagramas BPMN 2.0 (AS-IS e TO-BE) a partir de um modelo único:
  bpmn/*.bpmn  -> XML com Diagram Interchange (abre no Bizagi Modeler, bpmn.io, Camunda Modeler)
  bpmn/*.svg   -> imagem para o README

Uso:  python3 scripts/gerar_bpmn.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
COLW, LEFT, TOP = 124, 56, 40            # largura de coluna, margem esquerda (rótulo da raia), topo
W = {"task": 112, "gateway": 44, "start": 36, "end": 36}
H = {"task": 68, "gateway": 44, "start": 36, "end": 36}


class Diagrama:
    def __init__(self, id_, titulo, raias, lane_h, offset_y):
        self.id, self.titulo, self.raias, self.lane_h, self.offset_y = id_, titulo, raias, lane_h, offset_y
        self.nos, self.fluxos, self.notas = {}, [], []

    def no(self, id_, tipo, nome, raia, col, doc="", pos="acima"):
        self.nos[id_] = dict(id=id_, tipo=tipo, nome=nome, raia=raia, col=col, doc=doc, pos=pos)

    def fluxo(self, a, b, rotulo="", modo="auto"):
        self.fluxos.append(dict(id=f"F_{a}_{b}", a=a, b=b, rotulo=rotulo, modo=modo))

    def nota(self, id_, no, texto):
        self.notas.append(dict(id=id_, no=no, texto=texto))

    # ---- geometria
    def centro(self, n):
        cx = LEFT + n["col"] * COLW + COLW // 2 + 30
        cy = TOP + n["raia"] * self.lane_h + self.offset_y
        return cx, cy

    def caixa(self, n):
        cx, cy = self.centro(n)
        w, h = W[n["tipo"]], H[n["tipo"]]
        return cx - w // 2, cy - h // 2, w, h

    def largura(self):
        return LEFT + (max(n["col"] for n in self.nos.values()) + 1) * COLW + 60

    def altura(self):
        return TOP + len(self.raias) * self.lane_h + 20

    def rota(self, f):
        a, b = self.nos[f["a"]], self.nos[f["b"]]
        ax, ay, aw, ah = self.caixa(a)
        bx, by, bw, bh = self.caixa(b)
        acx, acy = self.centro(a)
        bcx, bcy = self.centro(b)
        m = f["modo"]
        if m == "vh_top":    # retrabalho: sobe do gateway e entra pelo topo do destino (evita sobrepor a saída dele)
            return [(acx, ay), (acx, by - 14), (bcx, by - 14), (bcx, by)]
        if m == "vh":        # sai por cima/baixo e entra pela esquerda do destino
            ys = ay if bcy < acy else ay + ah
            return [(acx, ys), (acx, bcy), (bx, bcy)]
        if acy == bcy:
            return [(ax + aw, acy), (bx, bcy)]
        mid = (ax + aw + bx) // 2
        return [(ax + aw, acy), (mid, acy), (mid, bcy), (bx, bcy)]

    # ---- BPMN XML
    def xml(self):
        tag = {"task": "task", "gateway": "exclusiveGateway", "start": "startEvent", "end": "endEvent"}
        L = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
             'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
             'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
             'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
             f'id="Defs_{self.id}" targetNamespace="http://example.org/Requisicao-legal-cbs-ibs">',
             f'  <bpmn:collaboration id="Colab_{self.id}">',
             f'    <bpmn:participant id="Part_{self.id}" name="{escape(self.titulo)}" processRef="Proc_{self.id}"/>',
             '  </bpmn:collaboration>',
             f'  <bpmn:process id="Proc_{self.id}" isExecutable="false">',
             f'    <bpmn:laneSet id="LaneSet_{self.id}">']
        for i, nome in enumerate(self.raias):
            L.append(f'      <bpmn:lane id="Lane_{self.id}_{i}" name="{escape(nome)}">')
            for n in self.nos.values():
                if n["raia"] == i:
                    L.append(f'        <bpmn:flowNodeRef>{n["id"]}</bpmn:flowNodeRef>')
            L.append('      </bpmn:lane>')
        L.append('    </bpmn:laneSet>')
        for n in self.nos.values():
            ent = [f.get("id") for f in self.fluxos if f["b"] == n["id"]]
            sai = [f.get("id") for f in self.fluxos if f["a"] == n["id"]]
            corpo = ""
            if n["doc"]:
                corpo += f'<bpmn:documentation>{escape(n["doc"])}</bpmn:documentation>'
            corpo += "".join(f"<bpmn:incoming>{x}</bpmn:incoming>" for x in ent)
            corpo += "".join(f"<bpmn:outgoing>{x}</bpmn:outgoing>" for x in sai)
            L.append(f'    <bpmn:{tag[n["tipo"]]} id="{n["id"]}" name="{escape(n["nome"])}">{corpo}</bpmn:{tag[n["tipo"]]}>')
        for f in self.fluxos:
            nome = f' name="{escape(f["rotulo"])}"' if f["rotulo"] else ""
            L.append(f'    <bpmn:sequenceFlow id="{f["id"]}"{nome} sourceRef="{f["a"]}" targetRef="{f["b"]}"/>')
        for nt in self.notas:
            L.append(f'    <bpmn:textAnnotation id="{nt["id"]}"><bpmn:text>{escape(nt["texto"])}</bpmn:text></bpmn:textAnnotation>')
            L.append(f'    <bpmn:association id="As_{nt["id"]}" sourceRef="{nt["no"]}" targetRef="{nt["id"]}"/>')
        L.append('  </bpmn:process>')
        L.append(f'  <bpmndi:BPMNDiagram id="Diag_{self.id}">')
        L.append(f'    <bpmndi:BPMNPlane id="Plane_{self.id}" bpmnElement="Colab_{self.id}">')
        wtot = self.largura() - 20
        L.append(f'      <bpmndi:BPMNShape id="S_Part_{self.id}" bpmnElement="Part_{self.id}" isHorizontal="true">'
                 f'<dc:Bounds x="20" y="{TOP}" width="{wtot}" height="{len(self.raias) * self.lane_h}"/></bpmndi:BPMNShape>')
        for i, _ in enumerate(self.raias):
            L.append(f'      <bpmndi:BPMNShape id="S_Lane_{self.id}_{i}" bpmnElement="Lane_{self.id}_{i}" isHorizontal="true">'
                     f'<dc:Bounds x="50" y="{TOP + i * self.lane_h}" width="{wtot - 30}" height="{self.lane_h}"/></bpmndi:BPMNShape>')
        for n in self.nos.values():
            x, y, w, h = self.caixa(n)
            extra = ' isMarkerVisible="true"' if n["tipo"] == "gateway" else ""
            L.append(f'      <bpmndi:BPMNShape id="S_{n["id"]}" bpmnElement="{n["id"]}"{extra}>'
                     f'<dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}"/></bpmndi:BPMNShape>')
        for nt in self.notas:
            x, y, w, h = self.nota_caixa(nt)
            L.append(f'      <bpmndi:BPMNShape id="S_{nt["id"]}" bpmnElement="{nt["id"]}">'
                     f'<dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}"/></bpmndi:BPMNShape>')
        for f in self.fluxos:
            pts = "".join(f'<di:waypoint x="{x}" y="{y}"/>' for x, y in self.rota(f))
            L.append(f'      <bpmndi:BPMNEdge id="E_{f["id"]}" bpmnElement="{f["id"]}">{pts}</bpmndi:BPMNEdge>')
        for nt in self.notas:
            x, y, w, h = self.nota_caixa(nt)
            nx, ny, nw, nh = self.caixa(self.nos[nt["no"]])
            L.append(f'      <bpmndi:BPMNEdge id="E_As_{nt["id"]}" bpmnElement="As_{nt["id"]}">'
                     f'<di:waypoint x="{nx + nw // 2}" y="{ny + nh}"/><di:waypoint x="{x + w // 2}" y="{y}"/></bpmndi:BPMNEdge>')
        L += ['    </bpmndi:BPMNPlane>', '  </bpmndi:BPMNDiagram>', '</bpmn:definitions>']
        return "\n".join(L)

    def nota_caixa(self, nt):
        n = self.nos[nt["no"]]
        cx, cy = self.centro(n)
        return cx - 60, cy + H[n["tipo"]] // 2 + 14, 120, 46

    # ---- SVG
    @staticmethod
    def quebra(txt, maxc):
        linhas, atual = [], ""
        for p in txt.split():
            if len(atual) + len(p) + (1 if atual else 0) <= maxc:
                atual = (atual + " " + p).strip()
            else:
                linhas.append(atual)
                atual = p
        if atual:
            linhas.append(atual)
        return linhas

    def texto(self, x, y, txt, maxc, size=11, anchor="middle", cor="#1f2933", peso="400"):
        ls = self.quebra(txt, maxc)
        y0 = y - (len(ls) - 1) * (size + 2) / 2
        out = [f'<text x="{x}" y="{y0 + (size * 0.36):.1f}" text-anchor="{anchor}" font-size="{size}" fill="{cor}" font-weight="{peso}">']
        for i, l in enumerate(ls):
            out.append(f'<tspan x="{x}" dy="{0 if i == 0 else size + 2}">{escape(l)}</tspan>')
        out.append("</text>")
        return "".join(out)

    def svg(self):
        wtot, htot = self.largura(), self.altura() + 24
        S = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wtot} {htot}" width="{wtot}" height="{htot}" '
             'font-family="Segoe UI, Helvetica, Arial, sans-serif">',
             '<defs><marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
             '<path d="M0 0 L10 5 L0 10 z" fill="#52606d"/></marker></defs>',
             f'<rect width="{wtot}" height="{htot}" fill="#ffffff"/>',
             f'<text x="20" y="26" font-size="15" font-weight="600" fill="#1f2933">{escape(self.titulo)}</text>']
        cores = ["#f5f7fa", "#ffffff"]
        for i, nome in enumerate(self.raias):
            y = TOP + i * self.lane_h
            S.append(f'<rect x="20" y="{y}" width="{wtot - 40}" height="{self.lane_h}" fill="{cores[i % 2]}" stroke="#cbd2d9"/>')
            S.append(f'<rect x="20" y="{y}" width="30" height="{self.lane_h}" fill="#e4e7eb" stroke="#cbd2d9"/>')
            S.append(f'<text transform="translate(40,{y + self.lane_h / 2}) rotate(-90)" text-anchor="middle" font-size="11" '
                     f'font-weight="600" fill="#323f4b">{escape(nome)}</text>')
        for f in self.fluxos:
            pts = self.rota(f)
            d = "M" + " L".join(f"{x},{y}" for x, y in pts)
            S.append(f'<path d="{d}" fill="none" stroke="#52606d" stroke-width="1.5" marker-end="url(#seta)"/>')
            if f["rotulo"]:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                lx, ly = (x1 + 10, y1 - 6) if y1 == y2 else (x1 + 6, y1 + (14 if y2 > y1 else -6))
                S.append(f'<text x="{lx}" y="{ly}" font-size="10" font-weight="600" fill="#1f2933">{escape(f["rotulo"])}</text>')
        for n in self.nos.values():
            x, y, w, h = self.caixa(n)
            cx, cy = self.centro(n)
            if n["tipo"] == "task":
                S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#ffffff" stroke="#3e4c59" stroke-width="1.5"/>')
                S.append(self.texto(cx, cy, n["nome"], 19))
            elif n["tipo"] == "gateway":
                S.append(f'<polygon points="{cx},{y} {x + w},{cy} {cx},{y + h} {x},{cy}" fill="#ffffff" stroke="#3e4c59" stroke-width="1.5"/>')
                S.append(f'<path d="M{cx - 8},{cy - 8} L{cx + 8},{cy + 8} M{cx + 8},{cy - 8} L{cx - 8},{cy + 8}" stroke="#3e4c59" stroke-width="2.5"/>')
                ty = y - 14 if n["pos"] == "acima" else y + h + 14
                S.append(self.texto(cx, ty, n["nome"], 20, size=10, peso="600"))
            else:
                sw = 1.5 if n["tipo"] == "start" else 4
                S.append(f'<circle cx="{cx}" cy="{cy}" r="{w // 2 - 2}" fill="#ffffff" stroke="#3e4c59" stroke-width="{sw}"/>')
                S.append(self.texto(cx, cy + 36, n["nome"], 20, size=10))
        for nt in self.notas:
            x, y, w, h = self.nota_caixa(nt)
            nx, ny, nw, nh = self.caixa(self.nos[nt["no"]])
            S.append(f'<line x1="{nx + nw // 2}" y1="{ny + nh}" x2="{x + w // 2}" y2="{y}" stroke="#9aa5b1" stroke-dasharray="3 3"/>')
            S.append(f'<path d="M{x + 10},{y} L{x},{y} L{x},{y + h} L{x + 10},{y + h}" fill="none" stroke="#9aa5b1" stroke-width="1.5"/>')
            S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fffbea" fill-opacity="0.9" stroke="none"/>')
            S.append(f'<path d="M{x + 10},{y} L{x},{y} L{x},{y + h} L{x + 10},{y + h}" fill="none" stroke="#b44d12" stroke-width="1.5"/>')
            S.append(self.texto(x + w // 2, y + h // 2, nt["texto"], 24, size=10, cor="#7c2d12"))
        S.append("</svg>")
        return "\n".join(S)


# ======================================================================= AS-IS
asis = Diagrama("asis", "AS-IS · Adequação legal tratada como demanda avulsa (situação-problema)",
                ["Área Fiscal", "Sustentação de TI", "Desenvolvimento", "Cliente"], lane_h=165, offset_y=62)
asis.no("A_S", "start", "Mudança na legislação percebida", 0, 0)
asis.no("A_T1", "task", "Avisar a TI por e-mail ou mensagem", 0, 1)
asis.no("A_T2", "task", "Abrir chamado (incidente ou melhoria)", 1, 2)
asis.no("A_T3", "task", "Analisar sob demanda, sem análise de impacto", 2, 3)
asis.no("A_T4", "task", "Desenvolver e testar informalmente", 2, 4)
asis.no("A_T5", "task", "Publicar a versão para todos os clientes", 2, 5)
asis.no("A_T6", "task", "Emitir documentos fiscais", 3, 6)
asis.no("A_G1", "gateway", "Rejeitou ou calculou errado?", 3, 7, pos="abaixo")
asis.no("A_E", "end", "Encerrado sem evidência", 3, 8)
for a, b, r, m in [("A_S", "A_T1", "", "auto"), ("A_T1", "A_T2", "", "auto"), ("A_T2", "A_T3", "", "auto"),
                   ("A_T3", "A_T4", "", "auto"), ("A_T4", "A_T5", "", "auto"), ("A_T5", "A_T6", "", "auto"),
                   ("A_T6", "A_G1", "", "auto"), ("A_G1", "A_T2", "Sim: novo chamado", "vh_top"), ("A_G1", "A_E", "Não", "auto")]:
    asis.fluxo(a, b, r, m)
asis.nota("A_N1", "A_T2", "Sem classificar requisição x mudança e sem prazo legal")
asis.nota("A_N2", "A_T3", "Sem impacto por módulo, regime ou cliente")
asis.nota("A_N3", "A_T4", "Sem plano de rollback nem critério de aceite")
asis.nota("A_N4", "A_T5", "Sem GMUD; todos os clientes ao mesmo tempo")
asis.nota("A_N5", "A_T6", "Erro só aparece na emissão do cliente")

# ======================================================================= TO-BE
tobe = Diagrama("tobe", "TO-BE · Gestão de requisições: exigência legal (CBS/IBS) da triagem à implantação (ITIL 4)",
                ["Área Fiscal", "Service Desk", "Desenvolvimento", "Homologação", "CAB / Mudanças"],
                lane_h=112, offset_y=56)
tobe.no("S", "start", "Nova exigência legal ou pedido do Fiscal", 0, 0)
tobe.no("T1", "task", "Analisar a norma e abrir a requisição", 0, 1,
        "Fiscal informa norma de origem, artigo, prazo legal e documentos afetados. Controle: COBIT 2019 MEA03.")
tobe.no("T2", "task", "Registrar e classificar a requisição", 1, 2,
        "Service Desk registra a requisição, define prioridade pelo prazo legal e aplica os critérios de classificação (docs/01-ficha-requisicao.md, seção 2).")
tobe.no("G0", "gateway", "Requisição padrão e pré-aprovada?", 1, 3)
tobe.no("TP", "task", "Atender pelo catálogo de requisições", 1, 4,
        "Itens padrão do catálogo (docs/09-catalogo-requisicoes.md): fluxo, aprovador e SLA já definidos.")
tobe.no("EP", "end", "Requisição atendida e fechada", 1, 5)
tobe.no("T3", "task", "Abrir RFC e analisar impacto e riscos", 4, 4,
        "Não é padrão: vira mudança normal (ITIL 4 Change enablement). Matriz módulo x documento x regime x cliente (docs/02-analise-impacto.md).")
tobe.no("T4", "task", "Planejar ondas, testes e rollback", 2, 5,
        "Define onda, cliente piloto, casos de teste, critérios de aceite e plano de rollback (RQ-17).")
tobe.no("T5", "task", "Desenvolver e pré-validar", 2, 6,
        "Inclui pré-validação interna antes da transmissão (RQ-12) e trilha de auditoria da parametrização (RQ-13).")
tobe.no("T6", "task", "Executar testes e registrar evidências", 3, 7,
        "Casos de teste rastreados ao requisito (docs/04-plano-testes.md). Evidência obrigatória para teste aprovado.")
tobe.no("G1", "gateway", "Testes aprovados?", 3, 8, pos="abaixo")
tobe.no("T7", "task", "Validar o resultado com o Fiscal", 0, 9,
        "Fiscal confirma que o resultado esperado corresponde à norma.")
tobe.no("T8", "task", "Registrar GMUD com plano de rollback", 1, 10,
        "Janela, versão, clientes da onda, rollback e responsáveis (docs/05-gmud-implantacao-rollback.md).")
tobe.no("T9", "task", "Avaliar a GMUD no CAB", 4, 11,
        "CAB confere evidências, risco residual e janela. Mudança emergencial segue rito reduzido.")
tobe.no("G2", "gateway", "GMUD aprovada?", 4, 12, pos="abaixo")
tobe.no("T10", "task", "Implantar por onda", 2, 13,
        "Piloto primeiro; demais clientes da onda depois da validação do piloto.")
tobe.no("T11", "task", "Validar as primeiras notas em produção", 1, 14,
        "Conferir autorização das primeiras notas emitidas e ausência de bloqueios da pré-validação.")
tobe.no("G3", "gateway", "Notas autorizadas?", 1, 15)
tobe.no("T12", "task", "Acionar rollback e abrir problema", 2, 16,
        "Critério de acionamento definido na GMUD; abre registro de problema para causa-raiz.")
tobe.no("T13", "task", "Consolidar evidências, registrar lições e encerrar", 1, 16,
        "Fecha a requisição com evidências anexadas e rastreabilidade atualizada; inclui revisão pós-implantação e itens de melhoria contínua.")
tobe.no("E1", "end", "Requisição encerrada", 1, 17)
tobe.no("E2", "end", "Onda revertida; replanejar", 2, 17)
for a, b, r, m in [("S", "T1", "", "auto"), ("T1", "T2", "", "auto"), ("T2", "G0", "", "auto"),
                   ("G0", "TP", "Sim", "auto"), ("TP", "EP", "", "auto"), ("G0", "T3", "Não", "vh"),
                   ("T3", "T4", "", "auto"), ("T4", "T5", "", "auto"), ("T5", "T6", "", "auto"), ("T6", "G1", "", "auto"),
                   ("G1", "T5", "Não", "vh_top"), ("G1", "T7", "Sim", "auto"), ("T7", "T8", "", "auto"),
                   ("T8", "T9", "", "auto"), ("T9", "G2", "", "auto"), ("G2", "T8", "Não", "vh_top"),
                   ("G2", "T10", "Sim", "auto"), ("T10", "T11", "", "auto"), ("T11", "G3", "", "auto"),
                   ("G3", "T13", "Sim", "auto"), ("G3", "T12", "Não", "vh"), ("T12", "E2", "", "auto"),
                   ("T13", "E1", "", "auto")]:
    tobe.fluxo(a, b, r, m)

if __name__ == "__main__":
    for dg, nome in [(asis, "adequacao-legal-as-is"), (tobe, "adequacao-legal-to-be")]:
        (RAIZ / "bpmn" / f"{nome}.bpmn").write_text(dg.xml(), encoding="utf-8")
        (RAIZ / "bpmn" / f"{nome}.svg").write_text(dg.svg(), encoding="utf-8")
        print("gerado:", nome, f"({len(dg.nos)} elementos, {len(dg.fluxos)} fluxos)")
