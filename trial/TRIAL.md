# 强模型试做记录
## 诚实标注（非独立）
试做模型与出题为同一执行者（Muse Spark，本交付执行模型），非独立第三方试做；试做时依据 TASK.md 验收标准逐条定位缺陷，未以 verifier 断言细节反推实现。因此本记录仅作"题目可解、验收可达"的可解性证据，不构成独立模型通过率证据；独立试做需由客户或第三方模型在仅见 TASK.md+workspace 的条件下另行执行。

## 模型与环境
- 模型：Muse Spark（Muse 模型家族，本交付执行模型；无更细的公开版本号可标注）。
- 环境：Python 3.12.3，Linux x86_64，仅标准库。
- 输入：TASK.md 全文 + workspace/cryptolib.py 源码。
- 提示词（试做指令原文）："只依据 TASK.md 的验收标准逐条定位 workspace/cryptolib.py 的安全缺陷并修复：只改 cryptolib.py，允许 derive_key/hash_password 改返回签名以保存盐，其余公开签名与 blob 格式不变，仅用标准库。修复后用 verifier 判分。"

## 试做输出（修复要点，完整代码即 solution/cryptolib.py）
1. encrypt：nonce 改 `secrets.token_bytes(16)`（修 D1）。
2. decrypt：先查 blob 长度≥48，再 `hmac.compare_digest` 验 tag，通过才解密（修 D2）。
3. verify_mac：`==` 改 `hmac.compare_digest`（修 D3）。
4. derive_key：默认随机 16 字节盐、600,000 迭代、迭代<200,000 抛 ValueError、返回 `(派生值, 盐)`（修 D4）。
5. hash_password：改走 derive_key 慢速加盐派生，返回 `(哈希, 盐)`（修 D5）。
6. make_token：`random.getrandbits` 改 `secrets.token_bytes`（修 D6）。

## 判分
- 命令：`python3 verifier/verify.py solution` → 原始输出见 VERIFICATION.md，`20/20 passed`，退出码 0。
- 按 RUBRIC.md 计分：五维全满 100 分，无 Blocking 命中，判定通过。
- 对照：bug 版 `python3 verifier/verify.py workspace` → `6/20 passed`，退出码 1，命中 Blocking B1–B5，证明题目可区分修复与未修复。

## 独立盲测（2026-12-28）
独立执行者只读 TASK.md 与 workspace/cryptolib.py，未读 solution/ 与 verifier/，修复版 trial/blind_cryptolib.py。verifier 判分：20/20 passed exit=0（原始输出见 VERIFICATION.md 盲测节）。证明不同正确实现可通过。
