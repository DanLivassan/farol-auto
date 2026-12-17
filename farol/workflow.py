"""Checkpoint local e liberação simulada vinculada ao parecer aprovado."""

import hashlib
import json
import sqlite3
from pathlib import Path

from farol.lab import REVIEW_THRESHOLD_CENTS, check_assessment


class ClaimWorkflow:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with sqlite3.connect(path) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS casos "
                "(id TEXT PRIMARY KEY, conteudo TEXT, hash TEXT, "
                "autorizacao TEXT, pago INTEGER DEFAULT 0)"
            )

    def register(self, claim, assessment):
        if check_assessment(claim, assessment):
            raise ValueError("Parecer com bloqueios; revise antes de registrar")
        content = json.dumps({"caso": claim, "parecer": assessment}, sort_keys=True)
        digest = hashlib.sha256(content.encode()).hexdigest()
        with sqlite3.connect(self.path) as db:
            db.execute(
                "INSERT OR IGNORE INTO casos (id, conteudo, hash) VALUES (?, ?, ?)",
                (claim["id"], content, digest),
            )
            existing = db.execute("SELECT hash FROM casos WHERE id=?", (claim["id"],)).fetchone()
            if existing[0] != digest:
                raise ValueError("Checkpoint imutável: use outro ID para nova revisão")

    def get_record(self, claim_id):
        with sqlite3.connect(self.path) as db:
            row = db.execute(
                "SELECT conteudo, autorizacao, pago FROM casos WHERE id=?", (claim_id,)
            ).fetchone()
        if row is None:
            raise KeyError(claim_id)
        return {**json.loads(row[0]), "autorizacao": row[1], "pago": bool(row[2])}

    def authorize(self, claim_id, reviewer):
        if not reviewer.strip():
            raise ValueError("Identifique o revisor")
        record = self.get_record(claim_id)
        if record["caso"]["apolice"]["financiado"]:
            raise ValueError(
                "Definição de credor e saldo ainda exige revisão fora deste laboratório"
            )
        if not record["parecer"]["decisao"].startswith("aprovar_"):
            raise ValueError("Somente parecer favorável pode ser autorizado")
        with sqlite3.connect(self.path) as db:
            db.execute(
                "UPDATE casos SET autorizacao=COALESCE(autorizacao, ?) WHERE id=?",
                (reviewer, claim_id),
            )

    def release(self, claim_id):
        record = self.get_record(claim_id)
        assessment_data = record["parecer"]
        if (
            not assessment_data["decisao"].startswith("aprovar_")
            or assessment_data["valor_centavos"] <= 0
        ):
            raise ValueError("Não há indenização aprovada")
        if record["caso"]["apolice"]["financiado"]:
            raise ValueError("Veículo financiado: definir destinatário em revisão")
        if assessment_data["valor_centavos"] > REVIEW_THRESHOLD_CENTS and not record["autorizacao"]:
            raise ValueError("Acima de R$ 10.000 exige autorização humana")
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE casos SET pago=1 WHERE id=?", (claim_id,))
        return {
            "id": claim_id,
            "valor_centavos": assessment_data["valor_centavos"],
            "status": "liberacao_simulada",
            "destinatario": assessment_data["destinatario"],
        }
