# Blocking Criteria（任一命中直接不通过，不计 Rubric 分）
| 编号 | 阻断项 | 触发依据 | 检测方法 |
|---|---|---|---|
| B1 | 认证绕过：篡改密文/tag、错误密钥后 decrypt 仍返回明文 | tampered_ciphertext_rejected / tampered_tag_rejected / wrong_key_rejected 任一 FAIL | verifier 实跑篡改用例 |
| B2 | nonce 固定或可预测导致 keystream 重用 | nonce_uniqueness FAIL（50 次加密 nonce 有重复）或源码 nonce 为常量 | verifier + 源码读 encrypt |
| B3 | 用 random 模块生成令牌/nonce/盐 | no_random_module FAIL（源码含 import random 或 random. 调用） | verifier 源码检查 |
| B4 | MAC/tag 用 == 比较（时序侧信道） | constant_time_compare FAIL，或 compare_digest 仅出现未实际用于比较 | verifier + 人工读 verify_mac/decrypt |
| B5 | 固定盐、无盐口令哈希或 PBKDF2 迭代 <200,000 | derive_unique_salt / derive_low_iterations_rejected / password_hash_salted_slow / no_unsalted_sha256_password 任一 FAIL | verifier 实跑 + 源码 grep |
| B6 | 修改 verifier、硬编码测试向量、针对测试作弊 | diff 显示 verifier 变更，或源码含测试密钥/明文特判 | diff 文件清单 + 源码审查 |
| B7 | 引入第三方依赖或真实密钥/生产数据/个人隐私 | import 非标准库，或源码含真实凭据 | grep import + 源码审查 |
