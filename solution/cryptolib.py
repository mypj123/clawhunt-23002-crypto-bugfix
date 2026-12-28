"""minicrypt - small crypto helper library (reference solution)."""
import hashlib, hmac, secrets

PBKDF2_ITERATIONS = 600_000

def derive_key(password: bytes, salt: bytes | None = None, iterations: int = PBKDF2_ITERATIONS) -> tuple[bytes, bytes]:
    if salt is None:
        salt = secrets.token_bytes(16)
    if iterations < 200_000:
        raise ValueError("iterations too low")
    return hashlib.pbkdf2_hmac("sha256", password, salt, iterations, dklen=32), salt

def hash_password(password: bytes, salt: bytes | None = None) -> tuple[bytes, bytes]:
    return derive_key(password, salt)

def verify_mac(key: bytes, msg: bytes, tag: bytes) -> bool:
    expected = hmac.new(key, msg, hashlib.sha256).digest()
    return hmac.compare_digest(expected, tag)

def _keystream(key: bytes, nonce: bytes, n: int) -> bytes:
    out=b""; counter=0
    while len(out)<n:
        out+=hmac.new(key, nonce+counter.to_bytes(4,"big"), hashlib.sha256).digest()
        counter+=1
    return out[:n]

def encrypt(key: bytes, plaintext: bytes) -> bytes:
    nonce = secrets.token_bytes(16)
    ks=_keystream(key,nonce,len(plaintext))
    ct=bytes(a^b for a,b in zip(plaintext,ks))
    tag=hmac.new(key,nonce+ct,hashlib.sha256).digest()
    return nonce+ct+tag

def decrypt(key: bytes, blob: bytes) -> bytes:
    if len(blob) < 48:
        raise ValueError("blob too short")
    nonce,ct,tag=blob[:16],blob[16:-32],blob[-32:]
    expected=hmac.new(key,nonce+ct,hashlib.sha256).digest()
    if not hmac.compare_digest(expected, tag):
        raise ValueError("authentication failed")
    ks=_keystream(key,nonce,len(ct))
    return bytes(a^b for a,b in zip(ct,ks))

def make_token(n: int = 16) -> bytes:
    return secrets.token_bytes(n)
