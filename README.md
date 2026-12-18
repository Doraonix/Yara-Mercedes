# Yara-Mercedes

参考一支"大自然里藏着同一个符号"的广告创意，给 Yara 做的竖屏短视频。

成片：`film/yara-or-nothing.mp4`（1080×1920，30fps，H.264 + AAC，25.1 秒）。选用符号方案 A，结尾一句 **YARA OR NOTHING**。

- `symbols/`：符号方案 A / B / C 的图和 SVG 矢量文件，以及结尾短句的排版预览
- `film/yara-or-nothing.mp4`：成片
- `src/config.py`：结尾短句 `TAGLINE`（定为 "YARA OR NOTHING"）和选用的符号 `SYMBOL`（A）
- `src/symbols.py`：三个符号的几何定义
- `src/draw.py`：抗锯齿线条绘制工具
- `src/boards.py`：生成方案图，运行 `python3 src/boards.py`（需要 numpy、Pillow）
- `assets/fonts/`：字体 Cinzel、Cormorant Garamond，SIL OFL 1.1 授权，许可证在同一目录（用于方案图）

成片结尾的手写体是 Kalam Light（Google Fonts，SIL OFL 1.1），只在渲染时使用，没有放进仓库。自然画面素材全部来自 Pexels（Pexels License，可免费使用和修改），素材本身不在仓库里。

参考视频（用户的录屏）及其截图、分析数据不在仓库里，也不会提交。
