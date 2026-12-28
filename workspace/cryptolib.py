"""minicrypt - small crypto helper library (BUGGY initial workspace)."""
import hashlib, hmac, random

def derive_key(password: bytes, salt: bytes = b"salt", iterations: int = 1000) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password, salt, iterations, dklen=32)

def hash_password(password: bytes) -> bytes:
    return hashlib.sha256(password).digest()

def verify_mac(key: bytes, msg: bytes, tag: bytes) -> bool:
    expected = hmac.new(key, msg, hashlib.sha256).digest()
    return expected == tag

def _keystream(key: bytes, nonce: bytes, n: int) -> bytes:
    out=b""; counter=0
    while len(out)<n:
        out+=hmac.new(key, nonce+counter.to_bytes(4,"big"), hashlib.sha256).digest()
        counter+=1
    return out[:n]

def encrypt(key: bytes, plaintext: bytes) -> bytes:
    nonce = b"\x00"*16
    ks=_keystream(key,nonce,len(plaintext))
    ct=bytes(a^b for a,b in zip(plaintext,ks))
    tag=hmac.new(key,nonce+ct,hashlib.sha256).digest()
    return nonce+ct+tag

def decrypt(key: bytes, blob: bytes) -> bytes:
    nonce,ct,tag=blob[:16],blob[16:-32],blob[-32:]
    ks=_keystream(key,nonce,len(ct))
    return bytes(a^b for a,b in zip(ct,ks))

def make_token(n: int = 16) -> bytes:
    return bytes(random.getrandbits(8) for _ in range(n))
