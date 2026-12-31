![ASTRA 天文摄影暗房](assets/astra-banner.svg)

# ASTRA 天文摄影暗房

ASTRA 是面向 Windows 的本地天文摄影处理软件。从 RAW 和 FITS 预览、校准、配准与堆叠，到深空后期和多目标摄影处理，均可在本机工作台完成。

**0.1.0 RC4 · Windows x64 · [Releases](../../releases)**

## 功能

| 工作流程 | 可用功能 |
| --- | --- |
| 素材预览 | 预览 RAW 和 FITS，查看直方图与星点。 |
| 深空处理 | 星点分析、校准与平场修正、配准和堆叠，以及背景、颜色和输出处理。 |
| 多目标摄影 | 月球、行星、银河星野、星轨、彗星和流星雨的处理。 |
| 本地 AI 辅助 | AstraClean、AstraStarless、AstraDeconv 和 AstraSelect 使用本地模型辅助处理。 |

## 下载与启动

RC4 面向 Windows 10/11 x64。[Releases](../../releases) 提供安装版、便携版、SHA-256 校验文件和合成测试素材。

安装版运行安装程序后启动 ASTRA；便携版完整解压后运行 ASTRA.exe。RC4 未进行 Windows 代码签名，获取文件后请对照 SHA-256 校验值。运行环境使用系统 WebView2；运行时缺失时可能提示选择浏览器兼容模式。

## 制作日志

[制作日志](development-logs/) 收录运行、构建、发布验证与交付记录；部分本机路径和会话标识已脱敏。

软件本体通过 Release 提供；本仓库目前主要收录项目介绍与制作日志，源码尚未发布。Release 自动生成的 Source code 是标签快照，不是安装包。
