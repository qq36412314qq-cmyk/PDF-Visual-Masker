# PDF Visual Masker - 可视化 PDF 脱敏工具

[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](https://www.microsoft.com/en-us/windows)

一个企业级的可视化 PDF 批量脱敏工具，支持多种脱敏模式、OCR 识别、规则系统和多语言支持。

[English](./README_EN.md) | **中文**

---

## 📖 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [使用说明](#使用说明)
- [脱敏模式详解](#脱敏模式详解)
- [项目结构](#项目结构)
- [技术栈](#技术栈)
- [免责声明](#免责声明)
- **[💝 支持作者](#支持作者)**
- [许可证](#许可证)

---

## ✨ 功能特性

- **📦 批量 PDF 处理**: 支持文件/文件夹批量导入，多线程处理不卡顿
- **🎯 可视化坐标拾取**: 在 PDF 画布上直接框选区域，自动获取坐标
- **🎨 5 种脱敏模式**:
  - ⬛ 黑色块覆盖（最安全）
  - 🌫️ 高斯模糊
  - 🟦 马赛克
  - 🔤 关键词前缀脱敏
  - 🔍 正则表达式匹配脱敏
- **📷 OCR 支持**: 处理纯扫描件/图片 PDF
- **📋 规则系统**: 新建、编辑、删除、导入、导出规则
- **🌐 多语言**: 中文/English 一键切换
- **🔒 安全合规**: 源文件只读，脱敏不可逆，操作日志记录
- **👁️ 实时预览**: 处理前预览效果，坐标区域可视化

---

## 📸 主界面预览

![PDF Visual Masker 主界面](ScreenShot.png)

---

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Windows 7/8/10/11

### 安装依赖

```bash
# 克隆项目
git clone https://github.com/qq36412314qq-cmyk/PDF-Visual-Masker.git
cd PDF-Visual-Masker

# 安装依赖
pip install -r requirements.txt
```

### 运行程序

```bash
python main.py
```

### 打包为可执行文件

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包
pyinstaller build_final.spec
```

---

## 📚 使用说明

### 1. 添加 PDF 文件

- 点击菜单 **文件** → **添加文件** 或 **添加文件夹**
- 或使用快捷键 `Ctrl + O`（添加文件）/ `Ctrl + Shift + O`（添加文件夹）

### 2. 可视化坐标拾取

- 在 PDF 预览区域按住鼠标左键拖动，框选需要脱敏的区域
- 选中的区域会显示为红色半透明矩形
- 支持框选多个区域
- 点击 **清除选择** 按钮可清除所有选择

### 3. 创建脱敏规则

1. 点击 **添加规则** 按钮
2. 配置规则参数：
   - **规则名称**: 输入描述性名称
   - **脱敏类型**: 选择脱敏模式（block/blur/mosaic/prefix/regex）
   - **页面范围**: 设置应用规则的页面（如 `1,3-5,8`，留空表示所有页面）
   - **其他参数**: 根据脱敏模式配置相应参数

### 4. 开始脱敏处理

- 点击 **Mask Current File** 处理当前文件
- 点击 **Mask All Files** 批量处理所有文件
- 处理完成后，脱敏文件保存在 `resources/outputs/` 目录

### 5. 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl + O` | 添加文件 |
| `Ctrl + Shift + O` | 添加文件夹 |
| `Ctrl + S` | 开始脱敏 |
| `Ctrl + Q` | 退出程序 |

---

## 🎨 脱敏模式详解

### 1. 黑色覆盖块 (block)

**原理**: 使用黑色矩形完全覆盖指定区域

**特点**:
- ✅ 最彻底、最安全的脱敏方式
- ✅ 无法恢复原始内容
- ✅ 适合处理高度敏感信息

**适用场景**: 身份证号、银行账号、密码等

### 2. 高斯模糊 (blur)

**原理**: 对指定区域应用高斯模糊效果

**特点**:
- ✅ 保留部分轮廓可见性
- ✅ 可调节模糊强度（1-20）

**适用场景**: 人脸照片、车牌号、签名等

### 3. 马赛克 (mosaic)

**原理**: 将图像区域转换为马赛克效果

**特点**:
- ✅ 像素化处理
- ✅ 可调节马赛克块大小（1-50）

**适用场景**: 人脸照片、敏感图片等

### 4. 关键词前缀脱敏 (prefix)

**原理**: 查找包含特定前缀的文本并覆盖

**特点**:
- ✅ 智能识别带前缀的敏感信息
- ✅ 前缀保留，内容脱敏
- ✅ 支持设置脱敏长度

**示例**:
```
原始文本：TFN: 123456789
匹配前缀：TFN:
脱敏长度：9
脱敏结果：TFN: *********
```

### 5. 正则表达式脱敏 (regex)

**原理**: 使用正则表达式匹配并覆盖文本

**特点**:
- ✅ 最灵活的脱敏方式
- ✅ 支持复杂匹配模式

**常用正则表达式**:

| 类型 | 正则表达式 |
|------|-----------|
| 手机号 | `1[3-9]\d{9}` |
| 身份证号 | `\d{17}[\dXx]` |
| 邮箱地址 | `[\w.-]+@[\w.-]+\.\w+` |
| 银行卡号 | `\d{16,19}` |
| IP 地址 | `\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}` |

---

## 📁 项目结构

```
pdf_visual_masker/
├── main.py                      # 程序入口
├── main_preload.py              # 预加载启动文件（打包用）
├── app/                         # 应用核心层
│   ├── config/                  # 全局配置
│   │   ├── app_config.py        # 应用配置
│   │   └── constants.py         # 常量定义
│   ├── core/                    # 核心引擎
│   │   ├── pdf_core.py          # PDF 加载、渲染、保存
│   │   ├── mask_core.py         # 脱敏算法实现
│   │   ├── ocr_core.py          # OCR 识别
│   │   ├── rule_core.py         # 规则系统
│   │   ├── document_parser.py   # 文档解析
│   │   └── excel_exporter.py    # Excel 导出
│   ├── batch/                   # 批量任务调度
│   │   └── task_runner.py       # 多线程任务调度
│   └── utils/                   # 通用工具
│       ├── file_utils.py        # 文件操作
│       ├── image_utils.py       # 图像处理
│       ├── log_utils.py         # 日志系统
│       └── validate_utils.py    # 校验工具
├── ui/                          # 用户界面层
│   ├── main_window.py           # 主窗口
│   ├── components/              # 可复用 UI 组件
│   │   ├── coordinate_picker.py # 坐标拾取组件
│   │   └── rule_widget.py       # 规则管理组件
│   ├── dialogs/                 # 对话框
│   ├── i18n/                    # 多语言
│   └── assets/                  # UI 资源
├── resources/                   # 运行时资源（自动创建）
│   ├── rules/                   # 规则模板
│   ├── temp/                    # 临时文件
│   ├── outputs/                 # 输出目录
│   └── logs/                    # 日志目录
├── build_final.spec             # PyInstaller 打包配置
├── requirements.txt             # 依赖列表
├── .gitignore                   # Git 忽略配置
└── README.md                    # 项目说明文档
```

---

## 🛠️ 技术栈

| 类别 | 技术 |
|------|------|
| **GUI** | PyQt6 >= 6.8.0 |
| **PDF 处理** | PyMuPDF (fitz) >= 1.25.0 |
| **OCR** | PaddleOCR >= 2.8.0 |
| **图像处理** | OpenCV >= 4.8.0, Pillow >= 10.0.0 |
| **数值计算** | NumPy >= 1.26.0 |
| **打包** | PyInstaller >= 6.0.0 |

---

## ⚠️ 免责声明

1. 本工具仅用于合法脱敏处理，请勿用于非法用途
2. 使用者应确保拥有被处理 PDF 文件的合法授权
3. 脱敏操作不可逆，请谨慎操作，建议先备份原文件
4. 作者不对因使用本工具造成的任何数据丢失或损坏负责
5. 使用本工具即表示您同意上述条款

---

## 💝 支持作者

如果您觉得本工具对您有帮助，欢迎支持作者的开发工作！您的支持将激励我继续优化和完善工具。

### 爱发电 (Ifadian)

[![爱发电](https://img.shields.io/badge/爱发电-支持作者-orange.svg)](https://ifdian.net/a/mykell)

点击下方链接支持作者：

**🔗 [https://ifdian.net/a/mykell](https://ifdian.net/a/mykell)**

### 其他支持方式

- ⭐ 给本项目点一个 Star
- 🐛 提交 Issue 反馈问题
- 📝 提交 PR 贡献代码
- 📢 分享推荐给需要的朋友

> **声明**: 捐赠完全自愿，不影响软件的正常使用。所有捐赠将用于项目的持续开发和维护。

---

## 📄 许可证

本项目采用 [MIT 许可证](https://opensource.org/licenses/MIT)

```
MIT License

Copyright (c) 2024 PDF Visual Masker

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 📞 联系我们

- **GitHub**: [qq36412314qq-cmyk](https://github.com/qq36412314qq-cmyk)
- **Issue 反馈**: [GitHub Issues](https://github.com/qq36412314qq-cmyk/PDF-Visual-Masker/issues)
- **更新日志**: [CHANGELOG.md](./CHANGELOG.md)

---

**最后更新**: 2026-06-01

**版本**: v2.1

---

> ⭐ 如果这个项目对您有帮助，请给我们一个 Star 支持！