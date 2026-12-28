# ClawHunt #23002 交付包
B6 Bug Fixing · 密码学库 · 专家。一道完整题：任务、初始环境、参考解、可执行 verifier、Rubric、Blocking Criteria、强模型试做、来源授权、真实运行记录齐全。

## 文件清单
| 文件 | 内容 |
|---|---|
| TASK.md | 任务说明、验收标准、允许修改范围与禁止行为、验收标准-文件对应表 |
| workspace/cryptolib.py | 初始环境（6 个叠加缺陷的 bug 版） |
| solution/cryptolib.py | 参考解（仅标准库） |
| verifier/verify.py | 可执行判分，20 项用例，只测公开契约 |
| RUBRIC.md | 每项分值、判定依据、验证方法、扣分条件 |
| BLOCKING.md | 逐条阻断项、触发依据、检测方法 |
| trial/TRIAL.md | 强模型试做记录（模型版本、提示词、输出、判分、非独立标注） |
| SOURCE.md | 来源、SPDX 许可证、商用与再分发授权 |
| VERIFICATION.md | 真实运行记录：环境版本、完整命令、退出码、原始输出、SHA256 清单 |

## 环境与运行
- 环境：Python 3.12.3（CPython，Linux x86_64），仅标准库（hashlib/hmac/secrets），无第三方依赖、无网络、无外部服务。
- 最低要求：Python ≥3.10（参考解使用 `bytes | None` 类型语法）。
- 在本目录执行：
  - `python3 verifier/verify.py solution` → 参考解应 `20/20 passed`，退出码 0。
  - `python3 verifier/verify.py workspace` → bug 版应 `6/20 passed`，退出码 1（证明题目可区分）。
- verifier 参数为含 `cryptolib.py` 的目录，可对任意候选实现目录运行判分。
