# 来源及逐份附件核查

核查日期：2026-12-03。资料保留在临时目录，未把论文、附录、视频或下载文件复制到仓库。本页是核查记录，不是队列数据。

## 一手材料

- [PNAS 文章页](https://www.pnas.org/doi/10.1073/pnas.2534093123) 与 [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13535145/) 已打开，读取正文、图例及 Methods。使用已存临时全文逐段核查，不用预印本替代。
- [SI Appendix 与附件全集](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13535145/supplementaryFiles)：PNAS 附件直链本次网页工具打不开；临时目录保留的 Europe PMC ZIP 完整通过 CRC，内含真实 PDF、39 个 XLSX 及 Movie S1，已读取 PDF 17 页文字与公式页图像、逐份解析所有 XLSX 的工作表和单元格。上层另有同名 HTML 错误响应，未误当成附件。新下载包超时，使用的是校验完整的旧包。
- Movie S1：已查看临时文件抽帧拼图，内容为小鼠示例的追踪、配置与组分析演示，不是人体回归的逐例参数表。
- [GitHub AutoGaitA](https://github.com/mahan-hosseini/AutoGaitA)：使用已克隆的公开仓库，核对提交 `784a2e2a175042fffc180bf59717fc8e6cc73c92` 的 README、common2D 分析、resources/utils.py、test_common2D_unit_3_analysis.py 与 test_utils.py。这是算法和额外几何测试的版本依据。
- [Zenodo 15373063](https://zenodo.org/records/15373063) 页面已打开，对应 v1.3.1；压缩包未另行下载，核对 GitHub 对应标签 `f3ba2dbc05da350fccf198d32a8ba9d0feff9342` 的源代码，不把两个版本当作独立验证实现。
- [官方文档](https://docs.google.com/document/d/1iQxSwqBW3VdIXHm-AtV4TGlgpJPDldogVx6qzscsGxA/edit)：本次网页工具打不开，检查临时保留的文档文本；[sciebo 示例入口](https://fz-juelich.sciebo.de/s/TdfZfAP4yiFZQyM) 本次也打不开，README 说明该处为仓库小鼠示例镜像，不将其当作新的人体数据。
- [MoVi-Toolbox](https://github.com/saeed1262/MoVi-Toolbox) 页面已打开。附录中的 MoVi 是工具适用性演示，本技能不使用三维行为数据；未下载完整 MoVi 原始视频或 MATLAB 数据。

## 附件逐项

PCA Info 列为 PC 1…PC N，行包含 Explained Var. (%)、Cumulative Explained Var. (%) 与各坐标/角度/速度/加速度特征载荷。PCA Features 列为 PC N Features / PC N Value。Statistics 列为各运动学量、Tukey's q、p value、CI、reject、sig. level，按周期百分比分组。这些不是个体临床阈值。

| 文件 | 工作表 | 已读取的列/内容 |
|---|---|---|
| pnas.2534093123.sd01.xlsx | S1 - Figure 2m - PCA Info | PC 1…PC 26；方差比例、累计比例及载荷；读取 14904 个非空单元格 |
| pnas.2534093123.sd02.xlsx | S2 - Figure 2m - PCA Features | PC 1 Features / PC 1 Value … PC 26 Features / PC 26 Value；读取 1092 个非空单元格 |
| pnas.2534093123.sd03.xlsx | S3 - Figure 3a - PCA Info | PC 1…PC 20；方差比例、累计比例及载荷；读取 15267 个非空单元格 |
| pnas.2534093123.sd04.xlsx | S4 - Figure 3a - PCA Features | PC 1 Features / PC 1 Value … PC 20 Features / PC 20 Value；读取 840 个非空单元格 |
| pnas.2534093123.sd05.xlsx | S5 - Figure 3b - PCA Info | PC 1…PC 17；方差比例、累计比例及载荷；读取 14436 个非空单元格 |
| pnas.2534093123.sd06.xlsx | S6 - Figure 3b - PCA Features | PC 1 Features / PC 1 Value … PC 17 Features / PC 17 Value；读取 714 个非空单元格 |
| pnas.2534093123.sd07.xlsx | S7 - Figure 3c - PCA Info | PC 1…PC 33；方差比例、累计比例及载荷；读取 18768 个非空单元格 |
| pnas.2534093123.sd08.xlsx | S8 - Figure 3c - PCA Features | PC 1 Features / PC 1 Value … PC 33 Features / PC 33 Value；读取 1386 个非空单元格 |
| pnas.2534093123.sd09.xlsx | S9 - Figure 3d - Statistics | Fe-Ti Angle、Tukey's q、p value、CI、reject、sig. level；读取 181 个非空单元格 |
| pnas.2534093123.sd10.xlsx | S10 - Figure 3e - Statistics | Ankle Angle、Tukey's q、p value、CI、reject、sig. level；读取 181 个非空单元格 |
| pnas.2534093123.sd11.xlsx | S11 - Figure 3f - Statistics | Ankle Angle、Tukey's q、p value、CI、reject、sig. level；读取 181 个非空单元格 |
| pnas.2534093123.sd12.xlsx | S12 - Figure 4d - Statistics | Hind paw tao x、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd13.xlsx | S13 - Figure 4e - Statistics | Ankle Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd14.xlsx | S14 - Figure 4f - Statistics | Knee Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd15.xlsx | S15 - Figure 4g - Statistics | Hip Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd16.xlsx | S16 - Figure 4h - PCA Info | PC 1…PC 38；方差比例、累计比例及载荷；读取 69303 个非空单元格 |
| pnas.2534093123.sd17.xlsx | S17 - Figure 4h - PCA Features | PC 1 Features / PC 1 Value … PC 38 Features / PC 38 Value；读取 1596 个非空单元格 |
| pnas.2534093123.sd18.xlsx | S18 - Figure 4i - Statistics | Ankle Angle、Tukey's q、p value、CI、reject、sig. level；读取 2281 个非空单元格 |
| pnas.2534093123.sd19.xlsx | S19 - Figure 4j - Statistics | Hind paw tao x、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd20.xlsx | S20 - Figure 4k - Statistics | Ankle Angle、Tukey's q、p value、CI、reject、sig. level；读取 2281 个非空单元格 |
| pnas.2534093123.sd21.xlsx | S21 - Figure 4l - PCA Info | PC 1…PC 39；方差比例、累计比例及载荷；读取 71080 个非空单元格 |
| pnas.2534093123.sd22.xlsx | S22 - Figure 4l - PCA Features | PC 1 Features / PC 1 Value … PC 39 Features / PC 39 Value；读取 1638 个非空单元格 |
| pnas.2534093123.sd23.xlsx | S23 - Figure S1 - PCA Info | PC 1…PC 10；方差比例、累计比例及载荷；读取 22573 个非空单元格 |
| pnas.2534093123.sd24.xlsx | S24 - Figure S1 - PCA Features | PC 1 Features / PC 1 Value … PC 10 Features / PC 10 Value；读取 420 个非空单元格 |
| pnas.2534093123.sd25.xlsx | S25 - Figure S4b,c - PCA Info | PC 1…PC 9；方差比例、累计比例及载荷；读取 7270 个非空单元格 |
| pnas.2534093123.sd26.xlsx | S26 - Figure S4b,c - PCA Feats | PC 1 Features / PC 1 Value … PC 9 Features / PC 9 Value；读取 378 个非空单元格 |
| pnas.2534093123.sd27.xlsx | S27 - Figure S4b,c - PCA IDs | Group、ID、PC 1、PC 2、PC 3、PC 4、PC 5、PC 6、PC 7、PC 8、PC 9；读取 143 个非空单元格 |
| pnas.2534093123.sd28.xlsx | S28 - Figure S4g - Statistics | Cx-Tr Angle、Tukey's q、p value、CI、reject、sig. level；读取 181 个非空单元格 |
| pnas.2534093123.sd29.xlsx | S29 - Figure S4h - Statistics | Hip Angle、Tukey's q、p value、CI、reject、sig. level；读取 181 个非空单元格 |
| pnas.2534093123.sd30.xlsx | S30 - Figure S5 - PCA Info | PC 1…PC 39；方差比例、累计比例及载荷；读取 22080 个非空单元格 |
| pnas.2534093123.sd31.xlsx | S31 - Figure S5 - PCA Features | PC 1 Features / PC 1 Value … PC 39 Features / PC 39 Value；读取 1638 个非空单元格 |
| pnas.2534093123.sd32.xlsx | S32 - Figure S6m - Statistics | Hind paw tao x、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd33.xlsx | S33 - Figure S6n - Stats Knee | Knee Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd34.xlsx | S34 - Figure S6n - Stats Hip | Hip Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd35.xlsx | S35 - Figure S6o - PCA Info | PC 1…PC 20；方差比例、累计比例及载荷；读取 37317 个非空单元格 |
| pnas.2534093123.sd36.xlsx | S36 - Figure S6o - PCA Features | PC 1 Features / PC 1 Value … PC 20 Features / PC 20 Value；读取 840 个非空单元格 |
| pnas.2534093123.sd37.xlsx | S37 - Figure S8b - Statistics | Knee Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd38.xlsx | S38 - Figure S8c - Statistics | Hip Angle、Tukey's q、p value、CI、reject、sig. level；读取 481 个非空单元格 |
| pnas.2534093123.sd39.xlsx | S39 - Human Dataset | ID、Age 、Height (m)、Sex；读取 196 个非空单元格 |

SI Appendix pp.1–6 为附件目录和 Extended Methods；pp.7–17 为引用、S1–S8 图例和 S1–S39 说明。S7/S8 是人体年龄组 PCA 的载荷/特征，S11 是人体踝角统计，S39 是两个人体年龄组的 ID、Age、Height (m)、Sex；这些文件没有同一人的完整原始坐标到最终步态数值的印出病例。

## 参数位置与校验的范围

本技能用到的数学定义见 contract.md 的可行性表。唯一默认方法参数为 25 bins（正文 Methods）。重采样测试使用正文明确印出的 5→10 和 20→10 映射。其余数值期待来自固定版本仓库的几何/分箱测试，并明确区分于正文例证；没有从图读数拟合、没有从外部计算器反推系数。

引用链接可供复核；运行不需要联网、公开队列、模型权重或补充表。
