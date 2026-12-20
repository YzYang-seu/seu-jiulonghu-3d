# 计算机楼的定位、照片和推定范围

## 坐标与间距

项目坐标沿用 [campus.model](../../modules/campus/model.py)，单位 m，+X 向东、+Y 向北、+Z 向上。塔楼东南角取南翼 way 的第 7 个顶点，世界锚点为 **(−63.55, −417.87, −5.56)**，Z 取项目地面 G。局部坐标先绕 Z 正转 0.004459832 rad（0.25552953°），再加锚点。旋转由北翼北檐两端的平面走向计算。单体各分区下探到 G − 0.27，验收草坪为 G − 0.088，沥青为 G − 0.023，入口平台为 G + 0.15。

[九龙湖场地](../../assets/九龙湖场地.json) 提供两翼及近处道路，[校园远景](../../assets/校园远景.json) 提供部分校验地标。原始地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，适用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。以下数值是用 Shapely 从项目未简化的平面点列算出的最短距离，保留两位小数仅供回归核对。建筑量至轮廓边界，道路量至中心线。

| 对照物 | way ID | 距北翼 299961623 | 距南翼 299961609 |
| --- | --- | ---: | ---: |
| 金智楼 | 299961621 | 123.07 | 124.27 |
| 电子电工实验楼 | 299961597 | 123.49 | 123.69 |
| 行政办公楼 | 300020042 | 166.46 | 133.96 |
| 李文正图书馆 | 300030310 | 360.44 | 403.09 |
| 中央大道 | 300176520 | 19.98 | 20.94 |
| 三江西路 | 630686700 | 18.48 | 63.80 |

两原始轮廓的最近间距约 10.40 m。北翼面积约 1,804 m²，南翼约 1,713 m²。东侧连接门厅、楼梯塔、檐口挑出和院内退台根据多角度照片补足。局部墙线正交化并保留两翼主要转折。上述平面距离不包含挑檐、台阶或导视牌。

## 照片对照

| 机位或部位 | 参考来源 | 采用的信息 |
| --- | --- | --- |
| 实拍方向 | [2013 年 10 月 2 日，Wikimedia Commons，P97335677](https://commons.wikimedia.org/wiki/File:School_of_Computer_Science,_Jiulonghu_Campus_of_Southeast_University_%28P97335677%29.jpg)，摄影 `_初音没有来_`，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | 从东南看南侧窗列和西端楼梯间、题字、角塔、门厅、北翼与屋脊的高低关系。按 1960 × 1302 取点 |
| 航拍方向 | [2022 年发布的学院毕业去向报道](https://it.sohu.com/a/541060172_121124214)中的[校园航拍](https://p5.itc.cn/q_70/images03/20220425/6c84dff308fb4f129d9beeb30f63980b.jpeg) | 两片折线坡屋面、塔顶退进、三副抛物面天线、北坡支架、入口铺装和自行车停放。1080 × 628 |
| 街角 | [腾讯内容平台的东南大学报道](https://so.html5.qq.com/page/real/search_news?docid=70000021_556649e7ada17352)中的[低视点照片](http://qqpublic.qpic.cn/qq_public/0/28-4206118464-751B7F20603F90F931E1B6E6FA7C9DD3/0?fmt=jpg&size=69&h=590&w=900&ppv=1) | 首层深色基座、塔身通高玻璃、四角支柱、题字和双臂灯。1002 × 657 |
| 入口仰视 | [2024 年学院相关报道](https://roll.sohu.com/a/798091377_121124217)的[细部照片](https://q9.itc.cn/q_70/images03/20240802/0266d865639c4ce89d4b0c978109c8ee.png) | 角塔百叶、层间带、框料、露台空调、幕墙外开窗 |
| 院牌及门廊 | [2025 年入口影像](https://www.douyin.com/video/7515696738259209472) | 三列中英文导视、金属外框、门廊学院牌、面砖尺度与绿篱关系 |

新闻与短视频中的画面通过公开检索索引核对，外链可能变动。另以 [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 核对校内方位。原照片、卫星底图及第三方网页均未随包分发，也未用于贴面。图中植物、标牌和设备随年份变化，优先采用较新近照中可辨认的入口细节。

### 如何量取与复核

[jlh_survey.py](jlh_survey.py) 记录三视图的人工选点、估计镜头和同一组空间坐标。用 36 mm 水平传感器、透视投影及相机滚转将特征点回投到照片的取点尺寸。标定比较用像素误差的二维均方根，按每个机位能辨认的点计算。构建时另用 Blender 自身投影检查相机写入与数学投影的一致性，容差 0.25 px。

| 视角 | 点数 | 拟合 RMS | 最大误差 |
| --- | ---: | ---: | ---: |
| 东南远望 | 16 | 7.28 px | 16.94 px |
| 东南航拍 | 16 | 5.24 px | 9.11 px |
| 东南街角 | 12 | 5.62 px | 12.68 px |

这些点参与了拟合，误差反映照片中屋檐、塔台等特征的对齐程度。没有独立现场测量，不能据此推断厘米级精度。

- **可见特征**包括五层立面、浅灰细面砖、深灰首层、窗下铝百叶、顶部退台、双翼坡顶、塔楼通风层、门厅开间及院牌所在一侧。可见窗洞均有深度、窗框和玻璃。
- **估计尺寸**包括各层楼面高差、面砖 240 × 60 mm 模数、12 mm 玻璃、檐口和屋面坡度。楼面相对 G 取 0.15、4.32、8.33、12.34、16.35 m，主檐 20.34 m，主脊 24.20 m，塔檐 28.25 m，塔尖 31.76 m。瓦脊、接闪带等细部会略高。
- **推定区域**包括街景中不可辨认的北、西立面、内院出口、平台背面、室内分隔、楼梯踏步、墙内设备、树种和停放车辆。西北与内院近照最有助于进一步复核。采光、季节、车位数及近景绿化用于验收，未作年代复原。

## 字形与素材

[inscriptions.json](inscriptions.json) 是固定排版的文字轮廓，单位为 0.1 mm。题字采用 [Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng) 2.003，院系名和英文采用 [Noto Sans CJK SC Bold](https://github.com/notofonts/noto-cjk) 2.004，均遵循 [SIL OFL 1.1](FONT_LICENSE.txt)。未分发字体文件。金属题字和徽记为近似重绘，未使用官方校徽图样或题字扫描件。

建筑材料由节点生成，无外部贴图依赖。验收布景从 [CC0 清单](../../assets/CC0.json) 和 [全馆素材清单](../../assets/全馆素材.json) 中选取以下 [Poly Haven CC0](https://polyhaven.com/license) 资源，文件版本与摘要由清单固定。

| 用途 | 资源和作者 |
| --- | --- |
| 日光和夕照 | [Derelict Airfield 01](https://polyhaven.com/a/derelict_airfield_01) · Alexander Scholten，[Kloppenheim 06](https://polyhaven.com/a/kloppenheim_06) · Greg Zaal |
| 植物 | [Tree Small 02](https://polyhaven.com/a/tree_small_02)、[Shrub 02](https://polyhaven.com/a/shrub_02)、[Shrub 04](https://polyhaven.com/a/shrub_04) · Rico Cilliers。[Grass Medium 01](https://polyhaven.com/a/grass_medium_01) · Rob Tuytel、Rico Cilliers |
| 路面和砖面 | [Asphalt 02](https://polyhaven.com/a/asphalt_02)、[Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02)、[Dirty Concrete](https://polyhaven.com/a/dirty_concrete) · Rob Tuytel |
| 路缘和草坪 | [Concrete Wall 006](https://polyhaven.com/a/concrete_wall_006) · Dario Barresi、Charlotte Baglioni，[Grass Ground](https://polyhaven.com/a/grass_ground) · Charlotte Baglioni |
