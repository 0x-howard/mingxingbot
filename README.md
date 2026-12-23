# mingxingbot

为抖音、小红书和视频号生成或检查美妆短视频的标题、简介与标签，支持教程、素人爆改、妆容展示和学校走秀。

将整个仓库放入 Agent 的技能目录，保留目录名 `mingxingbot`。按 [SKILL.md](SKILL.md) 的流程提供口述、封面或截图，确认素材关键词后出稿。

## 维护

- `references/` 存放分场景写作规则和取舍记录。
- `assets/` 存放规则、案例和搜索词库。
- `scripts/` 包含生成、诊断、改写与词库工具。

修改后在仓库根目录运行 `python3 -m unittest discover -s tests`。个人反馈记录放在 `tmp/` 下，避免提交。
