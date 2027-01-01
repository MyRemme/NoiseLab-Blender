# NoiseLab for Blender

**268 套程序化材质与特效，64 套 NPR，16 组噪波。** 适用 Blender 5.2 和 5.3，已在 5.2.2 LTS 与 5.3.1 验证安装。

![211 午夜剪影与 247 粉彩粉尘，下排是四种头雕风格](examples/NPR_211_247.png)

[下载 4.0.2 发布包](https://github.com/MyRemme/NoiseLab-Blender/releases/tag/v4.0.2) · [直接打开六套 NPR 展示工程](examples/NPR_211_247.blend) · [查看全部预设](CATALOG.md)

## 快速体验

1. 用 Blender 打开 `examples/NPR_211_247.blend`。工程已内置材质和几何节点，按空格播放或暂停。
2. 选中左上角的 211 调整月盘半径、掠过距离和轮廓强度。选中右上角的 247 调整粉点密度、揉擦半径和粉层浓度。
3. 下排四个头雕使用同一机位，依次展示朝阳二分、紫晶背光、钢笔素描和复古报刊。切换到材质预览查看真实着色。

## 安装和资产库

从 [Releases](https://github.com/MyRemme/NoiseLab-Blender/releases/latest) 选择一种使用方式。GitHub 自动生成的源码压缩包只含开发文件和精选示例。

| 发行文件 | 用途 |
| --- | --- |
| [NoiseLab-4.0.2.zip](https://github.com/MyRemme/NoiseLab-Blender/releases/download/v4.0.2/NoiseLab-4.0.2.zip) | 完整插件。在偏好设置里选择「从磁盘安装」，直接选择 ZIP。3D 视图按 N 打开 NoiseLab 侧栏。 |
| [NoiseLab_v4.0.2_Final.zip](https://github.com/MyRemme/NoiseLab-Blender/releases/download/v4.0.2/NoiseLab_v4.0.2_Final.zip) | 完整工程、14 条本地视频、源码、预览和复测数据。解压后打开 NoiseLab/index.html，也可直接注册 NoiseLab 目录为资产库。 |
| [NoiseLab_All_268.zip](https://github.com/MyRemme/NoiseLab-Blender/releases/download/v4.0.2/NoiseLab_All_268.zip) | 合并为一个 .blend，含 9 个场景。用场景下拉框切换 A–H 和噪波示例。 |

插件 4.0.2 沿用资产库名称 **NoiseLab 4.0**。每套提供材质、FX 修改器和成套对象。16 组噪波各有着色器与几何节点版本，共 836 项原生资产。已追加进旧工程的本地对象会保留旧效果。

## 4.0.2 更新

七套新配方保留原有分类和修改器参数。分库和合并版的 64 套 E/F 共核对 2,304 份网格，逐点相同。另有 [120 帧形状采样记录](docs/shapes.json) 和 [合并工程复核](docs/ef_all.json)。

| 预设 | 改动 |
| --- | --- |
| [188 焦外光圈](docs/188_frames.png) | 固定每个光点的圆心和深度，让不同层的完整光圈先后收成焦点。 |
| [203 扭摆阵列](docs/203_frames.png) | 连线与摆锤覆盖相邻单元，越界处保留完整轮廓。 |
| [167 蜂巢蜜脾](docs/167_frames.png) | 按六角室回填，保留共边。填满后视频最后两帧维持完成状态。 |
| [170 巧克力排块](docs/170_frames.png) | 模压纹路与流动前沿分开，熔液跨过沟槽时保持连续。 |
| [143 铜角](docs/143_frames.png) · [147 折光](docs/147_frames.png) · [151 针脚](docs/151_frames.png) | 随机值跟随真实结构，移除额外的方格。 |

## [4.0.1 更新](https://github.com/MyRemme/NoiseLab-Blender/releases/tag/v4.0.1)

- 211 的月盘亮区移除了孤立方斑，保留分档明暗、窄边高光与月盘运动。[逐帧对照](docs/211_frames.png)
- 247 将规则方格改为不规则软边颗粒，擦过的区域形成连续色层。[逐帧对照](docs/247_frames.png)
- [分库测试](docs/regression_split.json) 和 [单文件测试](docs/regression_all.json) 对 64 套 NPR 各测 48 组条件。其余 62 套 NPR 的场值与坐标保持一致。测试覆盖交付模型及指定条件。

## 开发

- [插件代码](addon/__init__.py) 和 [扩展清单](addon/blender_manifest.toml) 保留安装包内的目录结构。媒体文件和完整素材库随发行包提供。
- [资产生成脚本](addon/NoiseLab/source/) 包含节点配方、预览渲染与复测逻辑。[重建说明](addon/NoiseLab/source/README.md) 适用于已解压的完整工程副本。
- 运行 `python tools/assemble.py 路径/NoiseLab-4.0.2.zip 输出文件.zip`，使用校验通过的发行包提供素材，叠加仓库源码并重建本地插件。输出文件须使用新名称。
- [发行包校验值](SHA256SUMS.txt) 可用于下载后的完整性检查。
