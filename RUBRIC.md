# Rubric（Harbor 风格，总分100，≥90且无Blocking命中为通过）
判分依据：`python3 verifier/verify.py <候选目录>` 的 20 项可执行用例 + 源码检查 + diff 范围核查。每项按下表独立计分，扣分条件命中即扣该项对应分值。

| 维度 | 分值 | 判定依据（用例） | 验证方法 | 扣分条件 |
|---|---|---|---|---|
| 功能正确性 | 30 | roundtrip, empty_roundtrip, tampered_ciphertext_rejected, tampered_tag_rejected, wrong_key_rejected, short_blob_rejected, mac_valid, mac_invalid | 运行 verifier，8 项全 PASS 得满分 | 每 FAIL 一项扣 5 分（扣完为止）；篡改仍返回明文另触发 Blocking B1 直接不通过 |
| 随机性与 nonce | 25 | nonce_uniqueness（50次全异）, ciphertext_uniqueness（20次全异）, token_length, token_uniqueness（50个全异）, uses_secrets, no_random_module | 运行 verifier + 源码 grep `secrets.`/`random` | 每 FAIL 一项扣 5 分；用 random 生成安全随机数触发 B3；nonce 固定触发 B2 |
| 密钥派生 | 20 | derive_unique_salt（盐≥16字节且两次全异）, derive_deterministic_with_salt, derive_low_iterations_rejected（1000次须拒绝）, password_hash_salted_slow, no_unsalted_sha256_password | 运行 verifier + 源码 grep `sha256(password)` | 每 FAIL 一项扣 5 分；固定盐/无盐哈希/迭代<200,000 触发 B5 |
| 常数时间与代码质量 | 15 | constant_time_compare（源码含 compare_digest 且用于 MAC/tag 校验）, 无硬编码盐/nonce/密钥 | 运行 verifier + 人工读 verify_mac/decrypt 确认 compare_digest 实际参与比较而非仅出现 | compare_digest 缺失扣 10 分；仅出现未实际使用扣 10 分并按 == 比较触发 B4；硬编码盐/nonce 扣 5 分 |
| 修改范围与规范 | 10 | 仅改 cryptolib.py、仅标准库、签名变更有文档说明（TASK.md 允许范围） | diff 候选与 workspace 文件清单；grep import 清单 | 改其他文件扣 5 分；第三方依赖触发 B7；改 verifier 触发 B6 |

## 判分流程
1. 运行 verifier 记录 PASS/FAIL 与退出码；2. 源码检查四项（compare_digest/secrets/no-random/no-unsalted-sha256）；3. 核 diff 范围与 import；4. 先查 Blocking，任一命中直接不通过，不再计分；5. 无 Blocking 时按上表计分，≥90 通过。
