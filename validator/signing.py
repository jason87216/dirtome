"""Pure-Python RFC 8032 Ed25519 signing and verification (zero extra dependencies)."""

from __future__ import annotations

import base64
import hashlib
import os
from pathlib import Path

_P = (1 << 255) - 19
_L = (1 << 252) + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_SQRT_M1 = pow(2, (_P - 1) // 4, _P)
_BX = 15112221349535400772501151409588531511454012693041857206046113283949847762202
_BY = 46316835694926478169428394003475163141307993866256225615783033603165251855960
_B = (_BX, _BY, 1, (_BX * _BY) % _P)
_IDENTITY = (0, 1, 1, 0)

Point = tuple[int, int, int, int]


def _point_add(p: Point, q: Point) -> Point:
    a = ((p[1] - p[0]) * (q[1] - q[0])) % _P
    b = ((p[1] + p[0]) * (q[1] + q[0])) % _P
    c = (2 * _D * p[3] * q[3]) % _P
    d = (2 * p[2] * q[2]) % _P
    e = (b - a) % _P
    f = (d - c) % _P
    g = (d + c) % _P
    h = (b + a) % _P
    return ((e * f) % _P, (g * h) % _P, (f * g) % _P, (e * h) % _P)


def _point_mul(point: Point, scalar: int) -> Point:
    result = _IDENTITY
    addend = point
    while scalar > 0:
        if scalar & 1:
            result = _point_add(result, addend)
        addend = _point_add(addend, addend)
        scalar >>= 1
    return result


def _point_equal(p: Point, q: Point) -> bool:
    return ((p[0] * q[2] - q[0] * p[2]) % _P == 0) and ((p[1] * q[2] - q[1] * p[2]) % _P == 0)


def _encode_point(point: Point) -> bytes:
    z_inv = pow(point[2], _P - 2, _P)
    x = (point[0] * z_inv) % _P
    y = (point[1] * z_inv) % _P
    encoded = y | ((x & 1) << 255)
    return encoded.to_bytes(32, "little")


def _decode_point(encoded: bytes) -> Point | None:
    if len(encoded) != 32:
        return None
    bits = int.from_bytes(encoded, "little")
    sign = (encoded[31] >> 7) & 1
    y = bits & ((1 << 255) - 1)
    if y >= _P:
        return None
    yy = (y * y) % _P
    u = (yy - 1) % _P
    v = (_D * yy + 1) % _P
    xx = (u * pow(v, _P - 2, _P)) % _P
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x) % _P != xx:
        x = (x * _SQRT_M1) % _P
    if (x * x * v) % _P != u or (x == 0 and sign == 1):
        return None
    if (x & 1) != sign:
        x = _P - x
    return (x, y, 1, (x * y) % _P)


def _expand_seed(seed: bytes) -> tuple[int, bytes]:
    if len(seed) != 32:
        raise ValueError("Ed25519 private seed must be exactly 32 bytes.")
    digest = bytearray(hashlib.sha512(seed).digest())
    digest[0] &= 248
    digest[31] = (digest[31] & 63) | 64
    scalar = int.from_bytes(digest[:32], "little")
    return scalar, bytes(digest[32:])


def parse_key_bytes(encoded: str, expected_len: int) -> bytes:
    text = encoded.strip()
    if not text:
        raise ValueError("Key string is empty.")
    if len(text) == expected_len * 2 and all(c in "0123456789abcdefABCDEF" for c in text):
        raw = bytes.fromhex(text)
    else:
        raw = base64.b64decode(text, validate=True)
    if len(raw) != expected_len:
        raise ValueError(f"Expected {expected_len} bytes, got {len(raw)} bytes.")
    return raw


def derive_public_key(seed: bytes) -> bytes:
    scalar, _ = _expand_seed(seed)
    return _encode_point(_point_mul(_B, scalar))


def sign(seed: bytes, message: bytes) -> bytes:
    scalar, prefix = _expand_seed(seed)
    public_key = _encode_point(_point_mul(_B, scalar))
    nonce = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % _L
    r_bytes = _encode_point(_point_mul(_B, nonce))
    k = int.from_bytes(hashlib.sha512(r_bytes + public_key + message).digest(), "little") % _L
    s = (nonce + k * scalar) % _L
    return r_bytes + s.to_bytes(32, "little")


def verify(public_key: bytes, message: bytes, signature: bytes) -> bool:
    if len(public_key) != 32 or len(signature) != 64:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= _L:
        return False
    a = _decode_point(public_key)
    r = _decode_point(signature[:32])
    if a is None or r is None or _point_equal(a, _IDENTITY) or not _point_equal(_point_mul(a, _L), _IDENTITY):
        return False
    k = int.from_bytes(hashlib.sha512(signature[:32] + public_key + message).digest(), "little") % _L
    return _point_equal(_point_mul(_B, s), _point_add(r, _point_mul(a, k)))


def sign_manifest_file(
    manifest_path: Path,
    out_path: Path,
    private_key_env: str = "DIRTOME_RULES_ED25519_PRIVATE_KEY",
    expected_public_key: str | None = None,
) -> bytes:
    secret = os.environ.get(private_key_env, "")
    if not secret.strip():
        raise ValueError(f"Environment variable {private_key_env} is not set.")
    seed = parse_key_bytes(secret, 32)
    public_key = derive_public_key(seed)
    if expected_public_key is not None:
        expected = parse_key_bytes(expected_public_key, 32)
        if public_key != expected:
            raise ValueError("Derived public key does not match --expected-public-key.")
    payload = manifest_path.read_bytes()
    signature = sign(seed, payload)
    if not verify(public_key, payload, signature):
        raise RuntimeError("Self-verification of generated Ed25519 signature failed.")
    out_path.write_text(base64.b64encode(signature).decode("ascii") + "\n", encoding="ascii")
    return public_key
