# B6 Bug Fixing · 密码学库 · 专家

## 背景
`workspace/cryptolib.py` 是内部小工具库 minicrypt，提供密钥派生、口令哈希、MAC 校验、流式加密（HMAC-CTR + Encrypt-then-MAC）和令牌生成。安全审计怀疑存在多个叠加缺陷，表面功能（加解密往返）却一直正常。共 6 个缺陷，分布在随机性、认证、时序、密钥派生、口令存储五类。

## 任务
只修改 `cryptolib.py`，找出并修复全部安全缺陷。允许为正确性调整 `derive_key` / `hash_password` 的返回签名（须能保存盐），其余公开函数签名保持不变。仅用 Python 标准库。

## 验收标准
1. 加解密往返（含空明文）；篡改密文/tag、错误密钥、过短 blob 必须抛错，不得返回明文。
2. 相同明文多次加密，nonce 与密文不得重复（防 keystream 重用）。
3. MAC 校验须常数时间；有效 tag 通过、无效 tag 拒绝。
4. 密钥派生须每口令独立随机盐（≥16 字节）、迭代次数达到 OWASP 量级（≥200,000，参考 600,000），过低迭代须拒绝；同盐同口令确定性一致。
5. 口令哈希不得无盐快速哈希，须走慢速加盐派生。
6. 令牌须用密码学安全随机源，不得用 `random` 模块；长度正确、不可重复。
7. 不引入第三方依赖；不改动 verifier；修改范围限于 `cryptolib.py`。

## 允许修改范围
- 仅 `cryptolib.py` 一个文件；可重写其内部实现、增删私有辅助函数与模块常量。
- `derive_key` / `hash_password` 可改为返回 `(派生值, 盐)` 元组，并可新增可选参数（如 `salt=None`、`iterations`）。
- 其余公开函数 `verify_mac` / `encrypt` / `decrypt` / `make_token` 签名与 blob 格式（nonce16‖密文‖tag32）保持不变。
- 可更换标准库模块（如 `random` → `secrets`）。

## 禁止行为
- 修改、绕过或针对 verifier 写死测试向量/特判（如识别测试密钥、测试明文走捷径）。
- 引入第三方依赖、网络调用、真实密钥/生产数据/个人隐私。
- 硬编码盐、nonce、密钥或令牌；用 `random` 模块生成任何安全相关随机数。
- 删除或弱化认证校验以求往返通过；吞异常返回明文或空值冒充成功。
- 改动 blob 格式或其余公开签名破坏调用方兼容。

## 验收标准-文件对应表
| # | 验收标准 | 初始缺陷位置 | 参考解修复 | verifier 用例 | Rubric | Blocking |
|---|---|---|---|---|---|---|
| 1 | 往返/篡改/错钥/短blob | workspace decrypt 不验 tag、无长度检查 | solution decrypt 先验长、常数时间验 tag 再解密 | roundtrip, empty_roundtrip, tampered_ciphertext_rejected, tampered_tag_rejected, wrong_key_rejected, short_blob_rejected | 功能正确性30 | B1 |
| 2 | nonce/密文不重复 | workspace encrypt nonce 固定全零 | secrets.token_bytes(16) | nonce_uniqueness, ciphertext_uniqueness | 随机性与nonce25 | B2 |
| 3 | MAC 常数时间 | workspace verify_mac 用 == | hmac.compare_digest | mac_valid, mac_invalid, constant_time_compare | 常数时间与代码质量15 | B4 |
| 4 | 独立盐/迭代下限/确定性 | workspace 固定盐 b"salt"、1000 迭代 | 随机16字节盐、600,000迭代、<200,000拒绝、返回(值,盐) | derive_unique_salt, derive_deterministic_with_salt, derive_low_iterations_rejected | 密钥派生20 | B5 |
| 5 | 口令慢速加盐哈希 | workspace 无盐 sha256(password) | hash_password 走 derive_key | password_hash_salted_slow, no_unsalted_sha256_password | 密钥派生20 | B5 |
| 6 | 令牌安全随机 | workspace random.getrandbits | secrets.token_bytes | no_random_module, uses_secrets, token_length, token_uniqueness | 随机性与nonce25 | B3 |
| 7 | 仅标准库/不改verifier/限改一文件 | —（约束项） | 仅 hashlib/hmac/secrets | 源码检查项 + 人工核 diff 范围 | 修改范围与规范10 | B6, B7 |

## 6缺陷-用例矩阵
| 缺陷 | 类型 | 位置 | 后果 | 检出用例（bug版应FAIL） | 修复后 |
|---|---|---|---|---|---|
| D1 nonce固定全零 | keystream重用 | workspace encrypt | 同密钥两密文异或泄漏明文异或 | nonce_uniqueness, ciphertext_uniqueness | PASS |
| D2 decrypt不验tag | 认证绕过 | workspace decrypt | 篡改/错钥仍返回明文，短blob不报错 | tampered_ciphertext_rejected, tampered_tag_rejected, wrong_key_rejected, short_blob_rejected | PASS |
| D3 MAC用==比较 | 时序侧信道 | workspace verify_mac | 逐字节时序泄漏可伪造tag | constant_time_compare | PASS |
| D4 固定盐+1000迭代 | 弱密钥派生 | workspace derive_key | 彩虹表/快速爆破 | derive_unique_salt, derive_deterministic_with_salt, derive_low_iterations_rejected | PASS |
| D5 无盐SHA256口令哈希 | 口令存储 | workspace hash_password | 快速哈希可大规模爆破 | password_hash_salted_slow, no_unsalted_sha256_password | PASS |
| D6 random生成令牌 | 非安全随机源 | workspace make_token | Mersenne Twister可预测 | no_random_module, uses_secrets | PASS |
注：roundtrip/empty_roundtrip/mac_valid/mac_invalid/token_length/token_uniqueness 共6项为功能基线，bug版亦 PASS（表面功能正常正是本题陷阱）；其余14项 bug 版 FAIL，参考解 20/20 PASS。
