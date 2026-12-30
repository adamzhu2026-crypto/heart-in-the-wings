# 分镜与后期

剪辑直接在 Blender 时间轴中绑定 8 台相机，分镜见 shotlist.csv。无外部后期制作工程。encode.py 用 Python 标准库调用 FFmpeg 7.1，从 04_render 按次序编码成片并生成分镜预览。每段 60 帧，首中尾选择段内第 1、30、60 帧。小样为 640 × 360。match 为中帧原始副本。重建命令见 README.md。

输出使用 H.264、BT.709、逐行扫描、24 fps。主片 CRF 16，小样 CRF 27。未做插帧或后期变速。
