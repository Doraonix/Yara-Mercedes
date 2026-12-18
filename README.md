# Yara-Mercedes

参考一支"大自然里藏着同一个符号"的广告创意，给 Yara 做的竖屏短视频。

- `symbols/`：符号方案 A / B / C 的图和 SVG 矢量文件，以及结尾短句的排版预览
- `src/config.py`：结尾短句 `TAGLINE` 和选用的符号 `SYMBOL`，直接改这里
- `src/symbols.py`：三个符号的几何定义
- `src/draw.py`：抗锯齿线条绘制工具
- `src/boards.py`：生成方案图，运行 `python3 src/boards.py`（需要 numpy、Pillow）
- `assets/fonts/`：字体 Cinzel、Cormorant Garamond，SIL OFL 1.1 授权，许可证在同一目录

参考视频（用户的录屏）及其截图、分析数据不在仓库里，也不会提交。
