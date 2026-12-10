# 第 10 章 分布式光纤传感（ch10-distributed.tex）

## 题型索引
| 标签 | 题目长什么样 |
|---|---|
| ds:f-scatter / ds:scatter | 瑞利、布里渊、拉曼三种散射的频移、强度、敏感量对比 |
| ds:f-otdr / ds:r-otdr / ds:e-otdr | OTDR 定位、空间分辨率、最高重复频率、测损耗 |
| ds:otdr | OTDR 曲线上各种事件（盲区、熔接、连接器、弯曲、末端）的识别 |
| ds:phiotdr / ds:e-das | 相干 OTDR 与 Φ-OTDR 原理，DAS 能测的最高振动频率 |
| ds:f-raman / ds:e-raman | 拉曼反斯托克斯与斯托克斯之比随温度的变化 |
| ds:f-brillouin / ds:r-brillouin / ds:e-brillouin | 布里渊频移、温度应变系数、BOTDR 与 BOTDA 的区别 |
| ds:ofdr | OFDR 拍频定位与分辨率 |
| ds:compare / ds:r-choose | 各分布式技术对比，按被测量选技术 |

## 术语
术语 | 一句话白话 | 标签
---|---|---
分布式光纤传感 | 整根光纤都是传感器，连续可定位地测量 | ds:what
准分布式传感 | 沿光纤串起的离散传感点（如 FBG 阵列） | ds:what
瑞利散射 | 不变频的弹性散射，强度 ∝ $\lambda^{-4}$ | ds:scatter
拉曼散射 | 与分子振动交换能量，频移约 13 THz | ds:scatter
布里渊散射 | 与声波交换能量，频移约 11 GHz | ds:scatter
斯托克斯光 / 反斯托克斯光 | 频率降低 / 升高的散射光 | ds:scatter
受激布里渊散射 SBS | 强光下声波被放大的布里渊散射，阈值约 mW | ds:scatter
受激拉曼散射 SRS | 强光下的受激拉曼过程，阈值高 | ds:scatter
光时域反射仪 OTDR | 发脉冲、按回波时间定位的光纤雷达 | ds:otdr
空间分辨率 | 能区分的最小距离，cτ/(2n) | ds:otdr
盲区 | 强反射后探测器饱和看不清的一段 | ds:otdr
背向散射法 | 用 OTDR 测损耗、断点、接头 | ds:otdr
菲涅耳反射 | 端面或空气隙的反射，约 3.5% | ds:otdr
偏振光时域反射仪 POTDR | 测背向散射光偏振态的 OTDR | ds:potdr
相干 OTDR | 与本振外差接收，提高灵敏度 | ds:phiotdr
相位敏感 OTDR Φ-OTDR | 窄线宽光源，从散斑相位变化测振动 | ds:phiotdr
分布式声学传感 DAS | 用 Φ-OTDR 测声和振动 | ds:phiotdr
相位解包 | 把跳变的 2π 接起来恢复大相位 | ds:phiotdr
拉曼测温 ROTDR / DTS | 用反斯托克斯与斯托克斯强度比测温度 | ds:raman
玻尔兹曼分布 | 激发态分子数随温度增加，决定反斯托克斯强度 | ds:raman
布里渊频移 | νB = 2nVa/λ，随温度和应变线性变化 | ds:brillouin
BOTDR | 单端、自发布里渊、外差扫频 | ds:brillouin
BOTDA | 双端、脉冲泵浦加连续探测光的受激布里渊放大 | ds:brillouin
松套光纤 | 不受力只感温的参考光纤，用于分离温度与应变 | ds:brillouin
光频域反射仪 OFDR | 扫频激光，拍频正比于距离，亚毫米分辨率 | ds:ofdr
海底光缆 | 可直接用作分布式传感网的通信光缆 | ds:what
