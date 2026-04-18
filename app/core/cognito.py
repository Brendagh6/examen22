from __future__ import annotations

from dataclasses import dataclass

import requests
from jose import JWTError, jwt


@dataclass(frozen=True)
class CognitoConfig:
    issuer: str
    app_client_id: str


class CognitoTokenError(Exception):
    pass


def _fetch_jwks(issuer: str) -> dict:
    url = f"{issuer}/.well-known/jwks.json"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def decode_and_verify_cognito_jwt(token: str, cfg: CognitoConfig) -> dict:
    """
    Verifica firma y claims básicos contra JWKS del User Pool.
    - Valida issuer
    - Valida audience (client_id)
    """
    try:
        header = jwt.get_unverified_header(token)
    except JWTError as e:
        raise CognitoTokenError("Invalid token header") from e

    kid = header.get("kid")
    if not kid:
        raise CognitoTokenError("Missing kid")

    jwks = _fetch_jwks(cfg.issuer)
    keys = jwks.get("keys", [])
    key = next((k for k in keys if k.get("kid") == kid), None)
    if not key:
        raise CognitoTokenError("Unknown kid")

    try:
        # python-jose acepta un JWK dict como key
        payload = jwt.decode(
            token,
            key,
            algorithms=[header.get("alg", "RS256")],
            issuer=cfg.issuer,
            audience=cfg.app_client_id,
            options={"verify_at_hash": False},
        )
    except JWTError as e:
        raise CognitoTokenError("Invalid cognito token") from e

    return payload

