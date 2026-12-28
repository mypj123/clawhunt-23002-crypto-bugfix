#!/usr/bin/env python3
"""Verifier: usage python3 verifier/verify.py <dir-with-cryptolib.py>"""
import importlib.util, inspect, sys, pathlib
target=sys.argv[1] if len(sys.argv)>1 else "solution"
spec=importlib.util.spec_from_file_location("cryptolib", pathlib.Path(target)/"cryptolib.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src=pathlib.Path(target,"cryptolib.py").read_text()
results=[]
def check(name,fn):
    try:
        ok=bool(fn()); results.append((name,ok,"" if ok else "assertion false"))
    except Exception as e:
        results.append((name,False,f"{type(e).__name__}: {e}"))
key=b"K"*32
check("roundtrip", lambda: m.decrypt(key,m.encrypt(key,b"hello expert"))==b"hello expert")
check("empty_roundtrip", lambda: m.decrypt(key,m.encrypt(key,b""))==b"")
check("nonce_uniqueness", lambda: len({m.encrypt(key,b"same plaintext")[:16] for _ in range(50)})==50)
check("ciphertext_uniqueness", lambda: len({m.encrypt(key,b"same plaintext") for _ in range(20)})==20)
def tamper_ct():
    b=bytearray(m.encrypt(key,b"secret data")); b[20]^=1
    try: m.decrypt(key,bytes(b)); return False
    except Exception: return True
check("tampered_ciphertext_rejected", tamper_ct)
def tamper_tag():
    b=bytearray(m.encrypt(key,b"secret data")); b[-1]^=1
    try: m.decrypt(key,bytes(b)); return False
    except Exception: return True
check("tampered_tag_rejected", tamper_tag)
def wrong_key():
    blob=m.encrypt(key,b"secret")
    try: m.decrypt(b"X"*32,blob); return False
    except Exception: return True
check("wrong_key_rejected", wrong_key)
def _raises(fn):
    try: fn(); return False
    except Exception: return True
check("short_blob_rejected", lambda: _raises(lambda: m.decrypt(key,b"short")))
check("mac_valid", lambda: m.verify_mac(key,b"msg",__import__("hmac").new(key,b"msg",__import__("hashlib").sha256).digest()))
check("mac_invalid", lambda: not m.verify_mac(key,b"msg",b"\x00"*32))
check("constant_time_compare", lambda: "compare_digest" in src)
check("no_random_module", lambda: "import random" not in src and "random." not in src)
check("uses_secrets", lambda: "secrets." in src)
check("token_length", lambda: len(m.make_token(24))==24)
check("token_uniqueness", lambda: len({m.make_token() for _ in range(50)})==50)
def salt_unique():
    a=m.derive_key(b"pw"); b=m.derive_key(b"pw")
    return isinstance(a,tuple) and a[1]!=b[1] and a[0]!=b[0] and len(a[1])>=16
check("derive_unique_salt", salt_unique)
def salt_deterministic():
    a=m.derive_key(b"pw",salt=b"S"*16); b=m.derive_key(b"pw",salt=b"S"*16)
    return a==b and len(a[0])==32
check("derive_deterministic_with_salt", salt_deterministic)
check("derive_low_iterations_rejected", lambda: _raises(lambda: m.derive_key(b"pw",salt=b"S"*16,iterations=1000)))
def pw_salted():
    a=m.hash_password(b"pw"); b=m.hash_password(b"pw")
    return isinstance(a,tuple) and a!=b
check("password_hash_salted_slow", pw_salted)
check("no_unsalted_sha256_password", lambda: "sha256(password)" not in src)
passed=sum(1 for _,ok,_ in results if ok)
for name,ok,err in results:
    print(("PASS" if ok else "FAIL"),name,err)
print(f"{passed}/{len(results)} passed")
sys.exit(0 if passed==len(results) else 1)
