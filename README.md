![ASTRA 横幅，深蓝星场上的青色等值线与配准标记](assets/astra-banner.svg)

# ASTRA 天文摄影暗房

ASTRA 是面向 Windows 的本地天文摄影处理软件。从 RAW 和 FITS 预览、校准、配准与堆叠，到深空后期和多目标摄影处理，均可在本机工作台完成。

**0.1.0 RC4 · Windows x64 · GitHub Release 尚未发布**

[功能](#功能) · [下载与启动](#下载与启动) · [从源码开始](#从源码开始) · [目录与制作日志](#目录与制作日志)

## 功能

| 工作流程 | 可用功能 |
| --- | --- |
| 素材预览 | 预览 RAW 和 FITS，查看直方图与星点。相机和 RAW 压缩格式的支持范围见 [兼容性说明](docs/SELECT_COMPATIBILITY.md)。 |
| 深空处理 | 星点分析、暗场和平场等校准、星点配准、堆叠，随后进行背景与梯度校正、拉伸、精修和版本管理。 |
| 多模式摄影 | 月球、行星、银河星野、星轨、彗星和流星雨。各模式的输入、导出与适用条件见 [多模式摄影使用说明](docs/多模式摄影使用说明.md)。 |
| 本地 AI 辅助 | AstraClean、AstraStarless、AstraDeconv 和 AstraSelect 使用本地模型。AstraSelect 对真实项目中的同规格亮场给出中心区域评分，由用户复核并确认取舍。 |

## 下载与启动

RC4 面向 Windows 10/11 x64。待 GitHub Release 发布后，可在 Releases 页面选择以下文件。

| 版本 | 文件 | 启动方式 |
| --- | --- | --- |
| 安装版 | `ASTRA-0.1.0-rc4-win-x64-Setup.exe` | 运行安装程序，再启动 ASTRA。 |
| 便携版 | `ASTRA-0.1.0-rc4-win-x64.zip` | 完整解压到本地，再运行 `ASTRA.exe`。 |

RC4 未进行 Windows 代码签名。获取文件后，请核对来源及 [RC4 SHA-256 校验值](development-logs/release-checksums/ASTRA-0.1.0-rc4-win-x64-SHA256.txt)。桌面包自带 Python、本地推理运行时和模型，使用系统 WebView2。运行时缺失时可按提示选择浏览器兼容模式。启动、素材选择和输出位置见 [Windows 说明](packaging/windows/README.txt)。

## 从源码开始

准备 Python 3.12 x64 和 Node.js。在仓库根目录打开 PowerShell，创建虚拟环境、安装后端依赖、生成合成样片并启动本地服务。

~~~powershell
py -3.12 -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
backend/.venv/Scripts/python.exe research/generate.py
backend/.venv/Scripts/python.exe backend/server.py --root research/samples
~~~

另开一个 PowerShell 窗口，从仓库根目录启动前端。

~~~powershell
Set-Location frontend
npm ci
npm run dev
~~~

打开 [http://localhost:5173](http://localhost:5173) 预览合成样片。更多入口和测试命令见 [后端说明](backend/README.md)。Windows 打包所需的本地 Python、ONNX Runtime DirectML、WebView2 和前端产物见 [构建脚本](packaging/windows/build.py)。

## 目录与制作日志

| 路径 | 内容 |
| --- | --- |
| [frontend](frontend) | 软件界面、前端测试和开发依赖 |
| [backend](backend) | Python 服务、处理算法、CUDA 核函数和联调测试 |
| [contracts](contracts)、[sdk](sdk) | 接口、Schema、用例和客户端 |
| [docs](docs) | 使用手册、交付和交接说明 |
| [planning](planning) | 研发计划、数据采集和权利审查 |
| [research](research) | 实验脚本、验证报告、结果表和对照图 |
| [research/training](research/training) | 训练代码、Notebook、指标和 RC4 推理模型 |
| [development-logs](development-logs) | 前后端日志、宣传片制作记录和历版校验值 |

- **宣传片制作** · [内容提案](docs/宣传片内容提案.md) · [制作日志与工作文件](development-logs/film)
- **开发与打包** · [前端检查日志](development-logs/frontend-check.log) · [后端日志](development-logs/backend) · [历版校验值](development-logs/release-checksums)
- **样片与数据** · 合成样片可用脚本重建，也可从整理包的合成样片附件获取。部分实验需要单独准备观测样本、训练输入或中间产物。参见 [样片说明](research/README.md)、[D05 样本记录](research/training/D05_PUBLIC.md) 和 [数据审查](planning/09-M0-天文公开数据集与商业使用审查.md)。
