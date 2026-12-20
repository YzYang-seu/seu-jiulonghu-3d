# 九龙湖校区 · 计算机楼

[任务 #6](https://github.com/BewusstseinEwigkeit/seu-jiulonghu-3d/issues/6)　|　[定位、照片与授权](SOURCES.md)　|　[分区装配清单](assemble.json)

[下载可编辑单体](计算机楼.blend)（Git LFS，约 2 MiB）。使用 Blender 5.3.0 打开，可直接旋转到内院或屋顶检查，无需外部素材。

从中央大道西望，金色“计算机楼”题字在角塔左侧，门厅玻璃幕墙在角塔右侧。场地图把北翼记作计算机楼，把题字所在的南翼记作软件楼。两者在实景中共用东入口，因此以一个上级集合统筹，保留三个可单独链接的子集合。

| 集合 | 可复核的构件 |
| --- | --- |
| 北翼 · 299961623 | 三江西路一侧的折线轮廓、内院退台、空调、落水、折转屋面和支架 |
| 南翼 · 299961609 | 题字山墙、连续窗洞、内凹百叶、西端两折玻璃楼梯间、坡屋面 |
| 共用东入口 · 角塔与门厅 | 角塔折返楼梯、四向百叶与攒尖顶、架空门廊、九跨幕墙与上悬窗、三樘双开门、院系导视、露台天线 |

## 接入总装

单体集合名为 `科研区 · 计算机楼`。模型已在世界坐标中，链接后保持原变换。[装配清单](assemble.json) 默认链接随附的 `计算机楼.blend`。重建时 `asset.blend` 为独立候选件，复核通过后再用于替换。验收场景附带独立天空、太阳、路面、邻楼、植物和自行车，均留在分区测试中。

1. 在 [grounds.neighbors](../../modules/campus/grounds.py) 产生的“12 周边建筑/教学楼群与科研楼群”中替换上述两条 way 的主体、屋面、轮廓、窗带、竖梃和屋顶机房。保留占地多边形、随机数消费顺序及其它建筑。当前基线内两翼合计 291 个长方体构件和 6 组表面。可以在生成几何时按 way 过滤输出，避开整组删除。
2. 两轮廓距近景判定点均小于 524 m，且未收录在远景 JSON。当前 [horizon.context](../../modules/campus/horizon.py) 不会再生成这两栋。全局接线由主创处理。
3. 复核共用东入口和内院步道的植被、碰撞和门前地面。局部坐标下连廊约占 x = −19.97 至 −3.11，y = 9.00 至 21.46。门前铺装东接中央大道，院系导视中心在 (9.55, 5.43)。这几处要给总装的树、路缘和步行区留出交接空间。

## 重建与验证

使用项目规定的 Blender 5.3.0、Python 3、[项目基础依赖](../../requirements.txt) 和 Shapely 2.1 以上（需要约束 Delaunay 三角剖分，本次用 2.2.0）。先在仓库根目录完成 Git LFS 拉取和校验。单体、双跨试段和原体块均可离线重建。命令始终从仓库根目录执行。

```sh
python -B studio.py env
python -B contributions/research/make.py bay
python -B contributions/research/make.py asset
python -B studio.py check .runtime/research/asset.blend --kind asset
python -B studio.py build modules/assemble.py .runtime/research/linked.blend --kind asset --options contributions/research/assemble.json
python -B contributions/research/jlh_survey.py
python -B -m unittest discover -s contributions/research -p test_research.py -v
python -B -m unittest discover -s tests -p test_library.py
```

验收环境复用项目素材，默认从 `assets/CC0` 或 `STUDIO_ASSETS` 指向的目录读取。仅第一次补齐所需的缺失资源时使用 `--fetch`。脚本按清单验证文件大小和 SHA-256，并通过 `studio.py build` 保存、重开和检查。所有模式默认输出到 `.runtime/research/`，无需将大型工程或缓存放入仓库。

```sh
python -B contributions/research/make.py baseline
python -B contributions/research/make.py study --fetch
python -B contributions/research/make.py before
```

| 输出 | 用途 |
| --- | --- |
| `bay.blend` | 两跨局部试样，机位“两跨” |
| `baseline.blend` / `asset.blend` | 对比原体块和新单体的纯建筑成本 |
| `before.blend` / `study.blend` | 使用相同地景、日照、焦距和随机种子对照。第 1 帧为自然日光，第 2 帧为夕照，均未放置人物 |

`make.py` 负责坐标、文字剖分、旧体块提取和输入登记。`build.py` 在 Blender 内构建。`jlh_building.py`、`jlh_facade.py`、`jlh_entry.py`、`jlh_roof.py` 定义各类实体。`jlh_surface.py` 定义连续的面砖、玻璃、瓦材和金属。相同开间、遮阳、管件等共享网格。两翼设有楼板和视线内隔墙，楼梯间设有梯段、平台和扶手。后续室内布置与全校漫游碰撞仍需另行接入。
