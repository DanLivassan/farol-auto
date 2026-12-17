"""Valida a credencial e o papel do cliente HTTP."""

import os
import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials

_basic = HTTPBasic(auto_error=False)


def identify(credentials: Annotated[HTTPBasicCredentials | None, Depends(_basic)]):
    if credentials and credentials.username in {"operator", "agent"}:
        expected = os.getenv(f"FAROL_{credentials.username.upper()}_KEY")
        other_role = "operator" if credentials.username == "agent" else "agent"
        other_key = os.getenv(f"FAROL_{other_role.upper()}_KEY")
        if (
            expected
            and expected != other_key
            and secrets.compare_digest(credentials.password.encode(), expected.encode())
        ):
            return credentials.username
    raise HTTPException(
        401, "Credencial inválida", headers={"WWW-Authenticate": 'Basic realm="Farol Auto"'}
    )


def operator(request: Request, role: Annotated[str, Depends(identify)]):
    if role != "operator":
        raise HTTPException(403, "Esta operação exige um atendente")
    if request.method == "POST":
        origin = request.headers.get("origin")
        if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
            raise HTTPException(403, "Origem da requisição inválida")
    return role
