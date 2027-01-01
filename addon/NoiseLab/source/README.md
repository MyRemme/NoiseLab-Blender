# 4.0.2　新增资产的重建与复测

以下命令在独立的 NoiseLab 工程目录副本内执行。Blender 使用 5.2.2 LTS 后台模式。普通 Python 使用 Pillow、NumPy，视频编码使用 FFmpeg。原版 01_Noise.blend 和 A–D 作为固定输入保留，使用说明_31.md 与 [原版源文件说明](README_31.md) 适用于旧资产。

1. 在 source/extra_ef.py 或 source/extra_npr.py 中调整配方与条目，运行 `python -B source/merge40.py` 合并目录。编号 141–204 和 205–268 各 64 套。
2. 运行 `blender -b --factory-startup --offline-mode --python-exit-code 1 --python source/build40.py -- E F G H`。参数可只指定一个新类别。程序生成对应工程，运行三帧几何检查。材质与修改器共享配方，独立材质由着色器中的值节点驱动，配套修改器写入 nl_ 系列属性。
3. 使用同样的 Blender 命令前缀，依次运行 `source/render40.py -- stills E F G H`、普通 Python 的 `python -B source/atlas40.py E F G H`，再运行 Blender 的 `source/finish40.py -- E F G H`。临时图像写到 NoiseLab 旁的 work 目录。finish40 使用旧版同一 UUID 生成规则，更新原生预览。
4. 运行 Blender 的 `source/render40.py -- movie E F G H`，随后运行 `python -B source/movies40.py --ffmpeg ffmpeg E F G H`，可将 ffmpeg 替换为本机完整路径。
5. Blender 的 `source/check40.py` 检查四库参数，`source/audit40.py -- .` 检查原生资产。使用 `python -B source/web40.py` 更新离线目录。修改任意内容后应重新生成校验清单。

旧版 rebuild.py 和 bundle.py 使用 3.1 的数量与文件结构。请勿直接用它们打包 4.0。
## 4.0.1 复测与定向重建

以下步骤以独立工作副本为准，工程结构为 R40/NoiseLab 和 R401/NoiseLab。4.0.1 的 build40.py 和 extra_npr.py 已包含返修配方，整体重建沿用上面的步骤。临时文件写入 R401/work，首次运行可先新建该目录。

- 定向更新现有副本时，在 Blender 后台依次运行 source/revise401.py、source/render40.py -- stills G H，再用普通 Python 运行 source/atlas40.py --targeted G H，最后在 Blender 后台运行 source/refresh401.py。定向脚本会保存分库，只在工作副本内执行。重新生成影片沿用第 4 步的 G H 两组。
- 对照渲染先在 Blender 后台运行 source/proof401.py，再用普通 Python 运行 source/compare401.py 与 source/movieproof.py --ffmpeg ffmpeg。比对需要 4.0 旧库作参照。
- 将 source/All 内的两份生成与校验脚本复制到 R401/All 下，在 Blender 后台依次运行 build_all.py 和 check_all.py 可生成单文件合集。请将旧版单文件放在 R40/All/NoiseLab_268.blend。
- 验证脚本 source/regression.py 复制到 R401/verify 内运行。将 BLENDER_USER_CONFIG 设成 R401/verify 下独立的 config 绝对路径，然后按该脚本开头的命令执行。核对报告在 QA/NPR_401 内。


## 4.0.2 复测与定向重建

4.0.2 配方已写入 build40.py 和 extra_ef.py。要对旧工程的独立副本进行定向修复，在 R402/NoiseLab 下使用本版源码，保留 R401/NoiseLab 作为旧版参照。

1. 用 Blender 后台运行 source/revise402.py -- E F 和 source/render40.py -- stills E F。普通 Python 运行 source/atlas40.py --targeted E F，随后 Blender 后台运行 source/refresh402.py -- E F。操作会保存两个工作副本。再按第 4 步重建 E F 两部影片。
2. Blender 运行 source/proof402.py -- E F。普通 Python 依次运行 source/compare402.py 和 source/movieproof402.py --ffmpeg ffmpeg，生成材质与完整 FX 的图版和视频原帧核对。
3. 将 source/regression402.py 和 source/shape402.py 复制到 R402/verify，分别更名为 regression.py、shape.py。使用独立的 Blender 后台配置，按各自文件开头的命令运行。单文件构建参照上一版，将生成脚本放在 R402/All。图像和报告在 QA/EF_402 下。
