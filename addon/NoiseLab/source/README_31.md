# NoiseLab V3.1 复测说明

直接使用库无需运行任何脚本。以下命令在完整解压后的 **NoiseLab 目录** 中运行。建议在一份副本上操作，复测会更新同名 QA 报告。Blender 用 5.2.2 LTS 的独立后台进程。原用户场景和偏好不会被载入。外部 Python 只用于发布检查和重建，需要 NumPy、Pillow。视频使用 FFmpeg。

```powershell
blender -b --factory-startup --python-exit-code 1 --python source/check.py
blender -b --factory-startup --python-exit-code 1 --python source/check_shots.py
blender -b --factory-startup --python-exit-code 1 --python source/check_reuse.py
blender -b --factory-startup --python-exit-code 1 --python source/check_embers.py
blender -b --factory-startup --python-exit-code 1 --python source/check_timing.py
blender -b --factory-startup --python-exit-code 1 --python source/audit.py
python source/release_report.py
python source/verify.py ffmpeg strict
```

- check_embers.py 读取真实的实例点云和变换矩阵，逐帧追踪存活、冷却、编号、跳帧与暂停。它以实际岩面的属性再次计算出生时刻和采样位置。
- check_timing.py 对比 009、010、012、060、072 的保持段、辅助层轨迹及周期接缝。timing.py 提供共用的姿势与循环计算。
- audit.py 对 LOOK、FIELD 和核心组递归追踪连接。全量数值探针以 FIELD 和 GN 为准。原版审计报告作为对照基线。
- pause_demo.py 和 encode_demo.py 在完整重建过程中制作带计数的验证片。左边为 A 的 001，右边为独立岩体。灯光和相机按对照用途布置，岩体锁定在第 60 帧的朝向。
- 需要独立复核旧版时，把下方示例路径换成旧版解压后的 NoiseLab 目录。运行后再跑上方新版测试。原版程序不作为新版依赖。

```powershell
blender -b --factory-startup --python-exit-code 1 --python source/check_baseline.py -- D:\V3\NoiseLab
blender -b --factory-startup --python-exit-code 1 --python source/check_timing.py -- baseline D:\V3\NoiseLab
blender -b --factory-startup --python-exit-code 1 --python source/audit.py -- --baseline D:\V3\NoiseLab
```

## 完整版中的对照短片

[010 停帧](../TimingProof/010_Hold.mp4) 和 [012 循环](../TimingProof/012_Loop.mp4) 可以在 [离线目录](../index.html) 直接播放。TimingProof 目录含独立渲染和编码脚本，见 [专项说明](../TimingProof/实渲对照.md)。在副本中重做测试前先保留原始校验清单。若已重建源工程或重新生成了 timing.json，先在 NoiseLab 目录执行 python source/bundle.py manifest 以建立新基线。

只改离线目录时，可在 NoiseLab 目录执行 python source/gallery.py。重新提取封面请执行 python source/bundle.py posters --ffmpeg ffmpeg。完整性检查用 python source/bundle.py check，只读取文件。生成新归档请执行 python source/bundle.py pack --zip ../NoiseLab_Custom.zip，选择未被占用的新文件名。校验清单位于 QA/SHA256SUMS.txt，覆盖清单本身以外的全部交付文件。

## 节点中的火星数据

火星使用本地坐标。每个采样点的原始位置和稳定编号在筛选前保存，着色器从实例域读取余热。修改器同时输出网格和实例，获取实例属性需用求值对象的 evaluated_geometry().instances_pointcloud()。典型键如下。

| 属性 | 意义 |
| --- | --- |
| NL_ember_id、id | 采样点稳定编号 |
| NL_birth_position、NL_birth_normal | 未位移的局部采样位置、法线 |
| NL_launch_position | 加上出生时表面起伏后的发射位置 |
| NL_birth_frame、NL_age_frames、NL_life_frames | 已含暂停偏移的出生帧、经过帧数、寿命帧数 |
| NL_ember_heat、NL_radius | 归一化寿命衰减后的热量与半径 |
| instance_transform | 当前实例局部变换矩阵 |

本版修复了原先的寿命、停帧、周期输入。火星寿命也影响发光热带的宽度。对照时，同一出生点的基础弹道和出生时刻不随寿命改变，持续时间、半径、余热和存活总数会变。

# NoiseLab 源码

使用资产只要打开交付目录中的 .blend。这个目录用于改配方、检查或从头生成工程。建议复制一份再编辑。源码不会安装到 Blender 中。

## 按用途查文件

- core.py 和 build_core.py 构造 16 个着色器节点组和对应的 16 个几何节点组。
- catalog.json 保存编号、分类、模块、配方目标和调节项。编号 001–012 见 focus.py，其余分别见 earth.py、air.py、arts.py、future.py。各 *_fx.py 负责辅助几何、粒子与轨迹。
- assemble.py 把同一公式分别构造成材质和几何节点，build.py 把它们编入分类工程。
- hero.py 和 sparks.py 创建三个独立场景，render.py 生成分类图与速览帧。movies.py 负责中文标题、H.264 编码与关键帧提取。finish.py 将缩略图写入资产并分配资产目录。gallery.py 生成离线目录。
- check.py 校验主工程、逐帧场值和资产标记。check_reuse.py 在新场景中把每个 FX 应用到另一种网格。check_shots.py 校验三个独立镜头。verify.py 解码视频、逐格检查动态并验证目录引用。

## 重新生成

在这个文件夹中打开 PowerShell。示例使用已加入 PATH 的 Python 和 Blender。若未加入，可把命令中的可执行文件名换成本机绝对路径。最后一个目录须是新的目录。使用 Blender 5.2.2，推荐使用与原工程相同的 Windows 与 NVIDIA OptiX 环境。

只生成核心组与预览，另需 Python 3 运行调度脚本。

```powershell
python rebuild.py --blender blender --core-only D:\NoiseLab-Core-Test
```

完整构建还需外部 Python 环境中的 NumPy、Pillow，支持 drawtext、ASS 与 libx264 的 FFmpeg，以及可用于显示中文的本机字体。分类海报和全部动画都会重渲，耗时主要取决于显卡。建议留出至少 4 GB 可用空间。

```powershell
python rebuild.py --blender blender --ffmpeg ffmpeg --font C:\Windows\Fonts\msyh.ttc D:\NoiseLab-Full-Test
```

生成的工程在新目录下的 NoiseLab，源码副本在 src，临时 PNG 序列在 work。默认采用本地 Cycles 渲染，跨设备的降噪和画面采样可能略有差异。核心重建入口已执行验证。整套资产由各生成脚本分步构建并验证，未用整套调度命令再渲一遍。

## 修改单项

进入新目录，编辑 src 中对应编号的公式。下面两行先构建 005 和 009 的临时测试工程，再出水墨低分辨率构图预览。结果都在 work 中。先确保已生成 01_Noise.blend。要在资产浏览器中发布改过的配方，需重新生成相应分类工程、预览和目录。

```powershell
blender -b --factory-startup --python-exit-code 1 --python src/build.py -- 5 9
blender -b --factory-startup --python-exit-code 1 --python src/hero.py -- 5 test
```

