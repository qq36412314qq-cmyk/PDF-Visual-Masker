# PDF Visual Masker - Visual PDF Masking Tool

[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](https://www.microsoft.com/en-us/windows)

An enterprise-grade visual PDF batch masking tool with multiple masking modes, OCR recognition, rule system, and multi-language support.

**中文** | [English](./README_EN.md)

---

## 📖 Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Usage Guide](#usage-guide)
- [Masking Modes](#masking-modes)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Disclaimer](#disclaimer)
- **[💝 Support the Author](#support-the-author)**
- [License](#license)

---

## ✨ Features

- **📦 Batch PDF Processing**: Support file/folder batch import with multi-threaded processing
- **🎯 Visual Coordinate Picker**: Select areas directly on PDF canvas to auto-capture coordinates
- **🎨 5 Masking Modes**:
  - ⬛ Black Block Overlay (safest)
  - 🌫️ Gaussian Blur
  - 🟦 Mosaic
  - 🔤 Keyword Prefix Masking
  - 🔍 Regex Pattern Masking
- **📷 OCR Support**: Process scanned/image-based PDFs
- **📋 Rule System**: Create, edit, delete, import, export rules
- **🌐 Multi-language**: Chinese/English one-click switch
- **🔒 Security & Compliance**: Source file read-only, irreversible masking, operation logs
- **👁️ Real-time Preview**: Preview effects before processing, visual coordinate areas

---

## 📸 Screenshot

![PDF Visual Masker Main Interface](ScreenShot.png)

---

## 🚀 Quick Start

### Requirements

- Python 3.11+
- Windows 7/8/10/11

### Install Dependencies

```bash
# Clone the project
git clone https://github.com/qq36412314qq-cmyk/PDF-Visual-Masker.git
cd PDF-Visual-Masker

# Install dependencies
pip install -r requirements.txt
```

### Run the Application

```bash
python main.py
```

### Build Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build
pyinstaller build_final.spec
```

---

## 📚 Usage Guide

### 1. Add PDF Files

- Click **File** → **Add Files** or **Add Folder** in the menu
- Or use shortcuts `Ctrl + O` (Add Files) / `Ctrl + Shift + O` (Add Folder)

### 2. Visual Coordinate Picking

- Hold left mouse button and drag on PDF preview to select the area to mask
- Selected area displays as a red semi-transparent rectangle
- Supports selecting multiple areas
- Click **Clear Selections** button to clear all selections

### 3. Create Masking Rule

1. Click **Add Rule** button
2. Configure rule parameters:
   - **Rule Name**: Enter a descriptive name
   - **Mask Type**: Select masking mode (block/blur/mosaic/prefix/regex)
   - **Page Range**: Set pages to apply (e.g., `1,3-5,8`, empty means all pages)
   - **Other Parameters**: Configure based on the masking mode

### 4. Start Masking

- Click **Mask Current File** to process the current file
- Click **Mask All Files** to batch process all files
- When done, masked files are saved in `resources/outputs/` directory

### 5. Shortcuts

| Shortcut | Function |
|----------|----------|
| `Ctrl + O` | Add Files |
| `Ctrl + Shift + O` | Add Folder |
| `Ctrl + S` | Start Masking |
| `Ctrl + Q` | Exit Application |

---

## 🎨 Masking Modes

### 1. Black Block (block)

**Principle**: Use black rectangle to completely cover the specified area

**Features**:
- ✅ Most thorough and safest masking method
- ✅ Cannot recover original content
- ✅ Suitable for highly sensitive information

**Use Cases**: ID numbers, bank accounts, passwords, etc.

### 2. Gaussian Blur (blur)

**Principle**: Apply Gaussian blur effect to the specified area

**Features**:
- ✅ Retains partial outline visibility
- ✅ Adjustable blur strength (1-20)

**Use Cases**: Face photos, license plates, signatures, etc.

### 3. Mosaic (mosaic)

**Principle**: Convert image area to mosaic effect

**Features**:
- ✅ Pixelation processing
- ✅ Adjustable mosaic block size (1-50)

**Use Cases**: Face photos, sensitive images, etc.

### 4. Keyword Prefix (prefix)

**Principle**: Find text containing specific prefix and cover it

**Features**:
- ✅ Smart recognition of prefixed sensitive information
- ✅ Prefix retained, content masked
- ✅ Supports setting mask length

**Example**:
```
Original: TFN: 123456789
Prefix: TFN:
Mask Length: 9
Result: TFN: *********
```

### 5. Regex Pattern (regex)

**Principle**: Use regex to match and cover text

**Features**:
- ✅ Most flexible masking method
- ✅ Supports complex matching patterns

**Common Regex Patterns**:

| Type | Regex Pattern |
|------|--------------|
| Phone | `1[3-9]\d{9}` |
| ID Card | `\d{17}[\dXx]` |
| Email | `[\w.-]+@[\w.-]+\.\w+` |
| Bank Card | `\d{16,19}` |
| IP Address | `\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}` |

---

## 📁 Project Structure

```
pdf_visual_masker/
├── main.py                      # Entry point
├── main_preload.py              # Preload startup file (for packaging)
├── app/                         # Application core layer
│   ├── config/                  # Global configuration
│   ├── core/                    # Core engines
│   │   ├── pdf_core.py          # PDF loading, rendering, saving
│   │   ├── mask_core.py         # Masking algorithm implementation
│   │   ├── ocr_core.py          # OCR recognition
│   │   └── rule_core.py         # Rule system
│   ├── batch/                   # Batch task scheduling
│   └── utils/                   # Common utilities
├── ui/                          # UI layer
│   ├── main_window.py           # Main window
│   ├── components/              # Reusable UI components
│   ├── dialogs/                 # Dialogs
│   └── i18n/                    # Multi-language
├── resources/                   # Runtime resources (auto-created)
├── build_final.spec             # PyInstaller build config
├── requirements.txt             # Dependencies
├── .gitignore                   # Git ignore config
└── README.md                    # Documentation
```

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| **GUI** | PyQt6 >= 6.8.0 |
| **PDF Processing** | PyMuPDF (fitz) >= 1.25.0 |
| **OCR** | PaddleOCR >= 2.8.0 |
| **Image Processing** | OpenCV >= 4.8.0, Pillow >= 10.0.0 |
| **Numerical** | NumPy >= 1.26.0 |
| **Packaging** | PyInstaller >= 6.0.0 |

---

## ⚠️ Disclaimer

1. This tool is for legal masking purposes only, please do not use for illegal purposes
2. Users should ensure they have legal authorization for the PDF files being processed
3. Masking operations are irreversible, please proceed with caution, backup recommended
4. The author is not responsible for any data loss or damage caused by using this tool
5. Using this tool constitutes acceptance of these terms

---

## 💝 Support the Author

If you find this tool helpful, please consider supporting the author's development work! Your support will motivate me to continue improving and refining the tool.

### Ifadian (爱发电)

[![Ifadian](https://img.shields.io/badge/Ifadian-Support%20Author-orange.svg)](https://ifdian.net/a/mykell)

Click the link below to support the author:

**🔗 [https://ifdian.net/a/mykell](https://ifdian.net/a/mykell)**

### Other Ways to Support

- ⭐ Give this project a Star
- 🐛 Submit an Issue for feedback
- 📝 Submit a PR to contribute code
- 📢 Share and recommend to friends who need it

> **Statement**: Donations are completely voluntary and do not affect normal software usage. All donations will be used for the continuous development and maintenance of the project.

---

## 📄 License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT)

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

## 📞 Contact Us

- **GitHub**: [qq36412314qq-cmyk](https://github.com/qq36412314qq-cmyk)
- **Issue Feedback**: [GitHub Issues](https://github.com/qq36412314qq-cmyk/PDF-Visual-Masker/issues)

---

**Last Updated**: 2026-06-01

**Version**: v2.1

---

> ⭐ If this project helps you, please give us a Star!