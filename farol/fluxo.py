"""Checkpoint local e liberação simulada vinculada ao parecer aprovado."""

import hashlib
import json
import sqlite3
from pathlib import Path

from farol.laboratorio import conferir


class Fluxo:
    def __init__(self, caminho):
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        self.caminho = caminho
        with sqlite3.connect(caminho) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS casos "
                "(id TEXT PRIMARY KEY, conteudo TEXT, hash TEXT, "
                "autorizacao TEXT, pago INTEGER DEFAULT 0)"
            )

    def registrar(self, caso, parecer):
        if conferir(caso, parecer):
            raise ValueError("Parecer com bloqueios; revise antes de registrar")
        conteudo = json.dumps({"caso": caso, "parecer": parecer}, sort_keys=True)
        resumo = hashlib.sha256(conteudo.encode()).hexdigest()
        with sqlite3.connect(self.caminho) as db:
            anterior = db.execute("SELECT hash FROM casos WHERE id=?", (caso["id"],)).fetchone()
            if anterior and anterior[0] != resumo:
                raise ValueError("Checkpoint imutável: use outro ID para nova revisão")
            db.execute(
                "INSERT OR IGNORE INTO casos (id, conteudo, hash) VALUES (?, ?, ?)",
                (caso["id"], conteudo, resumo),
            )

    def consultar(self, identificador):
        with sqlite3.connect(self.caminho) as db:
            row = db.execute(
                "SELECT conteudo, autorizacao, pago FROM casos WHERE id=?", (identificador,)
            ).fetchone()
        if row is None:
            raise KeyError(identificador)
        return {**json.loads(row[0]), "autorizacao": row[1], "pago": bool(row[2])}

    def autorizar(self, identificador, revisor):
        if not revisor.strip():
            raise ValueError("Identifique o revisor")
        registro = self.consultar(identificador)
        if registro["caso"]["apolice"]["financiado"]:
            raise ValueError(
                "Definição de credor e saldo ainda exige revisão fora deste laboratório"
            )
        if not registro["parecer"]["decisao"].startswith("aprovar_"):
            raise ValueError("Somente parecer favorável pode ser autorizado")
        with sqlite3.connect(self.caminho) as db:
            db.execute(
                "UPDATE casos SET autorizacao=COALESCE(autorizacao, ?) WHERE id=?",
                (revisor, identificador),
            )

    def liberar(self, identificador):
        registro = self.consultar(identificador)
        p = registro["parecer"]
        if not p["decisao"].startswith("aprovar_") or p["valor_centavos"] <= 0:
            raise ValueError("Não há indenização aprovada")
        if registro["caso"]["apolice"]["financiado"]:
            raise ValueError("Veículo financiado: definir destinatário em revisão")
        if p["valor_centavos"] > 1_000_000 and not registro["autorizacao"]:
            raise ValueError("Acima de R$ 10.000 exige autorização humana")
        with sqlite3.connect(self.caminho) as db:
            db.execute("UPDATE casos SET pago=1 WHERE id=?", (identificador,))
        return {
            "id": identificador,
            "valor_centavos": p["valor_centavos"],
            "status": "liberacao_simulada",
            "destinatario": p["destinatario"],
        }
