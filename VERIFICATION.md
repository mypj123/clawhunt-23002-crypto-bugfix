# 真实运行记录

## 环境
- Python 3.12.3（CPython），Linux x86_64；仅标准库（hashlib/hmac/secrets），无第三方依赖。
- 工作目录：交付包根目录（clawhunt-23002/）。

## 完整命令、原始输出与退出码
```
$ python3 --version
Python 3.12.3
$ python3 verifier/verify.py solution
PASS roundtrip 
PASS empty_roundtrip 
PASS nonce_uniqueness 
PASS ciphertext_uniqueness 
PASS tampered_ciphertext_rejected 
PASS tampered_tag_rejected 
PASS wrong_key_rejected 
PASS short_blob_rejected 
PASS mac_valid 
PASS mac_invalid 
PASS constant_time_compare 
PASS no_random_module 
PASS uses_secrets 
PASS token_length 
PASS token_uniqueness 
PASS derive_unique_salt 
PASS derive_deterministic_with_salt 
PASS derive_low_iterations_rejected 
PASS password_hash_salted_slow 
PASS no_unsalted_sha256_password 
20/20 passed
exit=0
$ python3 verifier/verify.py workspace
PASS roundtrip 
PASS empty_roundtrip 
FAIL nonce_uniqueness assertion false
FAIL ciphertext_uniqueness assertion false
FAIL tampered_ciphertext_rejected assertion false
FAIL tampered_tag_rejected assertion false
FAIL wrong_key_rejected assertion false
FAIL short_blob_rejected assertion false
PASS mac_valid 
PASS mac_invalid 
FAIL constant_time_compare assertion false
FAIL no_random_module assertion false
FAIL uses_secrets assertion false
PASS token_length 
PASS token_uniqueness 
FAIL derive_unique_salt assertion false
FAIL derive_deterministic_with_salt TypeError: object of type 'int' has no len()
FAIL derive_low_iterations_rejected assertion false
FAIL password_hash_salted_slow assertion false
FAIL no_unsalted_sha256_password assertion false
6/20 passed
exit=1
```

结论：参考解 20/20 passed、退出码 0；bug 版 6/20 passed、退出码 1（6 项功能基线 PASS、14 项安全用例 FAIL，与 TASK.md 6缺陷-用例矩阵一致）。

## SHA256 清单（VERIFICATION.md 本身除外，避免自引用）
```
a6d20f1d017c1de3191fe5c487a621f4ce0c27bf1263c711416752b7ea820b70  README.md
f7b1b0401f9651b48f993812983e2d2a6dc9f98b5f1f2ba330b39d758d3ed985  TASK.md
cee3c380df438ba409d1ca55c8301dfbb4dfe84c205eeda8b563a73ea87368e6  RUBRIC.md
06dc2a7372d60f7fc5e33f3411c8bc36ff128a173567a6bc256b21c1f2fcb63f  BLOCKING.md
b0a2dce81ccb62ce44f82ad393105227c90af87305cbf7cc6ab2e5f47569dcfe  SOURCE.md
522697d9e216571c233f4cda278636523d19731e86556e38f5fdda704af0ef41  workspace/cryptolib.py
7105c09a7964e8304736e9b43289e65b570634035f4adf5d0f7839eb8f7a30dc  solution/cryptolib.py
a607b8466d1e1d74dd4c38dd83153c8d9bb1b8f6a263c1ff1baa76f4e67c109f  verifier/verify.py
ad44f80442895d6f3de99d66da7d22076090ac3111f51da96cce38bae9385785  trial/TRIAL.md
```
复核命令：`sha256sum -c` 对上表逐文件比对，或 `sha256sum <文件>` 与表中值核对。

## 盲测节
独立盲测verifier判分20/20 passed exit=0，修复版trial/blind_cryptolib.py。
