#!/usr/bin/env python3
"""Gera dashboard/index.html (autocontido, sem dependências externas) a partir de
dashboard/template.html + dashboard/dados.json. Rode depois de gerar_dados.py."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
tpl = (RAIZ / "dashboard" / "template.html").read_text(encoding="utf-8")
dados = (RAIZ / "dashboard" / "dados.json").read_text(encoding="utf-8").replace("</", "<\\/")
assert "/*__DADOS__*/" in tpl
(RAIZ / "dashboard" / "index.html").write_text(tpl.replace("/*__DADOS__*/", dados), encoding="utf-8")
print("gerado: dashboard/index.html")
