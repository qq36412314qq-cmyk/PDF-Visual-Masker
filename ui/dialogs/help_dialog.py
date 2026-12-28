from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QTabWidget, 
                            QWidget, QTextEdit, QLabel, QScrollArea)
from PyQt6.QtCore import Qt
from ui.i18n.lang_manager import lang_manager


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("")
        self.setMinimumSize(800, 600)
        self._setup_ui()
        self._retranslate_ui()
        lang_manager.language_changed.connect(self._retranslate_ui)
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 创建选项卡
        self._tabs = QTabWidget()
        
        # 快速入门选项卡
        self._quick_start_tab = QWidget()
        quick_layout = QVBoxLayout(self._quick_start_tab)
        
        self._quick_start_text = QTextEdit()
        self._quick_start_text.setReadOnly(True)
        quick_layout.addWidget(self._quick_start_text)
        
        # 功能说明选项卡
        self._features_tab = QWidget()
        features_layout = QVBoxLayout(self._features_tab)
        
        self._features_text = QTextEdit()
        self._features_text.setReadOnly(True)
        features_layout.addWidget(self._features_text)
        
        # 规则配置选项卡
        self._rules_tab = QWidget()
        rules_layout = QVBoxLayout(self._rules_tab)
        
        self._rules_text = QTextEdit()
        self._rules_text.setReadOnly(True)
        rules_layout.addWidget(self._rules_text)
        
        # 添加选项卡
        self._ui_elements = {}
        self._ui_elements['quick_start_tab'] = self._tabs.addTab(self._quick_start_tab, "")
        self._ui_elements['features_tab'] = self._tabs.addTab(self._features_tab, "")
        self._ui_elements['rules_tab'] = self._tabs.addTab(self._rules_tab, "")
        
        layout.addWidget(self._tabs)
    
    def _retranslate_ui(self):
        self.setWindowTitle(lang_manager.tr("Help"))
        self._tabs.setTabText(self._ui_elements['quick_start_tab'], lang_manager.tr("Quick Start"))
        self._tabs.setTabText(self._ui_elements['features_tab'], lang_manager.tr("Features"))
        self._tabs.setTabText(self._ui_elements['rules_tab'], lang_manager.tr("Rules"))
        
        self._quick_start_text.setHtml(self._get_quick_start_html())
        self._features_text.setHtml(self._get_features_html())
        self._rules_text.setHtml(self._get_rules_html())
    
    def _get_quick_start_html(self):
        if lang_manager.get_current_language() == "zh_CN":
            return """
                <h1>📖 快速入门</h1>
                <h2>1. 添加文件</h2>
                <p>点击菜单 <b>文件 → 添加文件</b> 或左侧 <b>添加文件</b> 按钮，选择要脱敏的 PDF 文件。</p>
                <p>也可以点击 <b>添加文件夹</b> 批量添加整个文件夹的 PDF 文件。</p>
                
                <h2>2. 预览 PDF</h2>
                <p>在左侧文件列表中点击文件，在中间预览区查看内容。</p>
                <p>使用 <b>上一页</b> / <b>下一页</b> 按钮翻页。</p>
                
                <h2>3. 划选区域</h2>
                <p>在预览区域按住鼠标左键拖动，框选需要脱敏的区域。</p>
                <p>选中区域会显示为红色半透明。</p>
                
                <h2>4. 创建规则</h2>
                <p>点击右侧的 <b>Add Rule</b> 按钮，弹出规则编辑对话框。</p>
                <p>填写规则名称，选择脱敏类型，设置参数后保存。</p>
                
                <h2>5. 执行脱敏</h2>
                <p>点击底部的 <b>脱敏当前文件</b> 或 <b>脱敏所有文件</b> 按钮。</p>
                <p>脱敏后的文件保存在 <b>resources/outputs</b> 目录。</p>
                
                <h2>6. 查看结果</h2>
                <p>点击菜单 <b>文件 → 打开输出目录</b> 查看脱敏后的文件。</p>
            """
        else:
            return """
                <h1>📖 Quick Start</h1>
                <h2>1. Add Files</h2>
                <p>Click menu <b>File → Add File</b> or left panel <b>Add File</b> button, select PDF files to mask.</p>
                <p>Or click <b>Add Folder</b> to batch add all PDFs in a folder.</p>
                
                <h2>2. Preview PDF</h2>
                <p>Click a file in left list, view content in middle preview panel.</p>
                <p>Use <b>Previous</b> / <b>Next</b> buttons to navigate pages.</p>
                
                <h2>3. Select Regions</h2>
                <p>Hold left mouse button and drag in preview area, select regions to mask.</p>
                <p>Selected regions are shown as semi-transparent red.</p>
                
                <h2>4. Create Rules</h2>
                <p>Click <b>Add Rule</b> button on right panel, rule editor dialog opens.</p>
                <p>Fill rule name, select mask type, set parameters and save.</p>
                
                <h2>5. Apply Masking</h2>
                <p>Click bottom <b>Mask Current File</b> or <b>Mask All Files</b> button.</p>
                <p>Masked files are saved in <b>resources/outputs</b> folder.</p>
                
                <h2>6. View Results</h2>
                <p>Click menu <b>File → Open Output Folder</b> to view masked files.</p>
            """
    
    def _get_features_html(self):
        if lang_manager.get_current_language() == "zh_CN":
            return """
                <h1>🛠 功能说明</h1>
                
                <h2>🖱 区域脱敏</h2>
                <p>直接在 PDF 上框选区域进行脱敏，支持：</p>
                <ul>
                    <li><b>黑色覆盖</b> - 完全隐藏内容</li>
                    <li><b>高斯模糊</b> - 模糊显示</li>
                    <li><b>马赛克</b> - 像素化处理</li>
                </ul>
                
                <h2>🏷 前缀脱敏</h2>
                <p>通过前缀匹配自动识别文本进行脱敏。例如：</p>
                <ul>
                    <li>输入前缀 "TFN:"</li>
                    <li>设置脱敏长度</li>
                    <li>自动隐藏前缀后内容</li>
                </ul>
                
                <h2>🔍 正则表达式脱敏</h2>
                <p>使用正则表达式模式匹配，支持：</p>
                <ul>
                    <li>手机号：1[3-9]\\d{9}</li>
                    <li>身份证：\\d{17}[\\dXx]</li>
                    <li>邮箱：[\\w.-]+@[\\w.-]+\\.\\w+</li>
                </ul>
                
                <h2>📁 文件名配置</h2>
                <p>自定义脱敏后文件的命名规则，支持：</p>
                <ul>
                    <li><b>原文件名</b> - 使用原始文件名</li>
                    <li><b>标题</b> - 使用从PDF提取的标题</li>
                    <li><b>主体</b> - 使用从PDF提取的主体信息</li>
                    <li><b>日期</b> - 使用从PDF提取的日期</li>
                    <li><b>多项组合</b> - 勾选多项时会将多项内容用下划线组合为文件名</li>
                </ul>
                <p><b>如何使用：</b></p>
                <ol>
                    <li>点击菜单「设置 → 关键词库」</li>
                    <li>在弹出的关键词库管理窗口中，点击「文件名配置」按钮</li>
                    <li>勾选需要的选项</li>
                    <li>点击「确定」保存配置</li>
                </ol>
                
                <h2>📦 批量处理</h2>
                <ul>
                    <li>支持同时添加多个文件或整个文件夹</li>
                    <li>一次性应用规则到所有文件</li>
                    <li>实时显示处理进度</li>
                </ul>
                
                <h2>📋 规则管理</h2>
                <ul>
                    <li>创建和编辑多个规则</li>
                    <li>支持多页规则（不同页不同区域）</li>
                    <li>规则导入导出（.maskrule 格式）</li>
                </ul>
                
                <h2>📊 Excel导出功能</h2>
                <p>在脱敏之前采集PDF文件中的信息并导出到Excel。</p>
                
                <h3>基本设置</h3>
                <ul>
                    <li><b>开启文件处理记录</b>：启用Excel导出功能</li>
                    <li><b>打开输出文件夹</b>：查看导出的Excel文件</li>
                </ul>
                
                <h3>列配置</h3>
                <p>支持配置5个采集列：Title、Name、Date、TFN、Our Reference</p>
                <ul>
                    <li><b>关键词列表</b>：添加用于匹配的关键词</li>
                    <li><b>包含关键词</b>：控制采集行为（见下方说明）</li>
                </ul>
                
                <h3>采集逻辑说明</h3>
                <ul>
                    <li><b>勾选"包含关键词"</b>：采集整行内容，包含关键词本身</li>
                    <li><b>不勾选</b>：只采集关键词后面的数据（自动处理冒号分隔）</li>
                </ul>
                
                <h4>示例</h4>
                <p>假设PDF中有一行：<code>Invoice No: INV-2024-001</code></p>
                <ul>
                    <li>关键词：<code>Invoice No</code></li>
                    <li><b>包含关键词</b> → 采集结果：<code>Invoice No: INV-2024-001</code></li>
                    <li><b>不包含关键词</b> → 采集结果：<code>INV-2024-001</code></li>
                </ul>
                
                <h3>累加操作</h3>
                <ul>
                    <li>使用固定文件名：<code>processing_records.xlsx</code></li>
                    <li>每次处理自动追加到现有文件</li>
                    <li>不会创建新文件，所有记录累加保存</li>
                </ul>
                
                <h3>注意事项</h3>
                <ul>
                    <li>信息采集在脱敏操作之前进行</li>
                    <li>确保采集的是原始未脱敏数据</li>
                    <li>Excel文件保存在 <code>resources/outputs</code> 目录</li>
                </ul>
            """
        else:
            return """
                <h1>🛠 Features</h1>
                
                <h2>🖱 Region Masking</h2>
                <p>Select regions directly on PDF for masking, supports:</p>
                <ul>
                    <li><b>Black Block</b> - Completely hide content</li>
                    <li><b>Gaussian Blur</b> - Blur display</li>
                    <li><b>Mosaic</b> - Pixelation effect</li>
                </ul>
                
                <h2>🏷 Prefix Masking</h2>
                <p>Auto detect and mask text by prefix matching. Example:</p>
                <ul>
                    <li>Enter prefix "TFN:"</li>
                    <li>Set mask length</li>
                    <li>Auto hide content after prefix</li>
                </ul>
                
                <h2>🔍 Regex Masking</h2>
                <p>Use regex patterns for matching, supports:</p>
                <ul>
                    <li>Phone: 1[3-9]\\d{9}</li>
                    <li>ID: \\d{17}[\\dXx]</li>
                    <li>Email: [\\w.-]+@[\\w.-]+\\.\\w+</li>
                </ul>
                
                <h2>📁 Filename Configuration</h2>
                <p>Customize the naming rule for masked files, supports:</p>
                <ul>
                    <li><b>Original filename</b> - Use the original filename</li>
                    <li><b>Title (from PDF)</b> - Use title extracted from PDF</li>
                    <li><b>Subject (from PDF)</b> - Use subject extracted from PDF</li>
                    <li><b>Date (from PDF)</b> - Use date extracted from PDF</li>
                    <li><b>Multiple options combination</b> - Combine multiple selected options with underscores</li>
                </ul>
                <p><b>How to use:</b></p>
                <ol>
                    <li>Click menu "Settings → Keyword Library"</li>
                    <li>In the Keyword Library Management window, click "Filename Config" button</li>
                    <li>Check the options you need</li>
                    <li>Click "OK" to save configuration</li>
                </ol>
                
                <h2>📦 Batch Processing</h2>
                <ul>
                    <li>Add multiple files or entire folder</li>
                    <li>Apply rules to all files at once</li>
                    <li>Real-time progress display</li>
                </ul>
                
                <h2>📋 Rule Management</h2>
                <ul>
                    <li>Create and edit multiple rules</li>
                    <li>Multi-page rules (different regions for different pages)</li>
                    <li>Rule import/export (.maskrule format)</li>
                </ul>
                
                <h2>📊 Excel Export</h2>
                <p>Capture information from PDF files before masking and export to Excel.</p>
                
                <h3>Basic Settings</h3>
                <ul>
                    <li><b>Enable Export</b>: Enable Excel export feature</li>
                    <li><b>Open Output Folder</b>: View exported Excel files</li>
                </ul>
                
                <h3>Column Configuration</h3>
                <p>Supports 5 capture columns: Title, Name, Date, TFN, Our Reference</p>
                <ul>
                    <li><b>Keyword List</b>: Add keywords for matching</li>
                    <li><b>Include Keyword</b>: Control capture behavior (see below)</li>
                </ul>
                
                <h3>Capture Logic</h3>
                <ul>
                    <li><b>Checked "Include Keyword"</b>: Capture entire line including keyword</li>
                    <li><b>Unchecked</b>: Only capture data after keyword (handles colon separator)</li>
                </ul>
                
                <h4>Example</h4>
                <p>Suppose PDF has line: <code>Invoice No: INV-2024-001</code></p>
                <ul>
                    <li>Keyword: <code>Invoice No</code></li>
                    <li><b>Include Keyword</b> → Result: <code>Invoice No: INV-2024-001</code></li>
                    <li><b>Exclude Keyword</b> → Result: <code>INV-2024-001</code></li>
                </ul>
                
                <h3>Append Mode</h3>
                <ul>
                    <li>Uses fixed filename: <code>processing_records.xlsx</code></li>
                    <li>New records are appended to existing file automatically</li>
                    <li>No new files created, all records accumulate</li>
                </ul>
                
                <h3>Notes</h3>
                <ul>
                    <li>Data capture happens before masking operations</li>
                    <li>Ensures original unmasked data is captured</li>
                    <li>Excel files saved in <code>resources/outputs</code> folder</li>
                </ul>
            """
    
    def _get_rules_html(self):
        if lang_manager.get_current_language() == "zh_CN":
            return """
                <h1>📝 规则配置</h1>
                
                <h2>规则基本信息</h2>
                <ul>
                    <li><b>规则名称</b>：用于识别和管理规则</li>
                    <li><b>脱敏类型</b>：选择要使用的脱敏方式</li>
                </ul>
                
                <h2>页面范围设置</h2>
                <ul>
                    <li><b>空</b>：所有页面</li>
                    <li><b>单个页码</b>：如 "1"（第1页）</li>
                    <li><b>范围</b>：如 "1-5"（第1-5页）</li>
                    <li><b>混合</b>：如 "1,3-5,8"（第1、3-5、8页）</li>
                </ul>
                
                <h2>区域配置</h2>
                <ul>
                    <li>直接在预览界面划选区域</li>
                    <li>支持划选多个区域</li>
                    <li>区域可以在规则编辑中查看</li>
                </ul>
                
                <h2>文本脱敏配置</h2>
                <h3>前缀脱敏</h3>
                <ul>
                    <li>勾选"启用前缀脱敏"</li>
                    <li>添加一个或多个前缀</li>
                    <li>设置脱敏长度（0=全部覆盖）</li>
                </ul>
                
                <h3>正则表达式脱敏</h3>
                <ul>
                    <li>勾选"启用正则脱敏"</li>
                    <li>添加一个或多个正则表达式</li>
                    <li>测试正则匹配效果</li>
                </ul>
                
                <h4>📋 正则表达式示例</h4>
                <p><b>示例 1：脱敏 &lt;12345450&gt;551&lt; 中的 12345450</b></p>
                <p>对于格式为 <code>&lt;数字&gt;551&lt;</code> 的文本，要脱敏中间的数字部分：</p>
                <ul>
                    <li><b>需求</b>：将 &lt;12345450&gt;551&lt; 中的 12345450 脱敏</li>
                    <li><b>方法 1：匹配 &lt; 后的数字</b></li>
                    <ul>
                        <li>正则表达式：<code>&lt;\d+&gt;</code>（匹配 &lt; 后紧跟数字的部分）</li>
                        <li>效果：会将 &lt;12345450&gt; 整个区域脱敏</li>
                    </ul>
                    <li><b>方法 2：如果文本被分割为多个单词</b></li>
                    <ul>
                        <li>如果 &lt;12345450&gt;551&lt; 被拆分为 &lt;12345450&gt; 和 551&lt;</li>
                        <li>可以使用：<code>&lt;\d+&gt;</code> 来匹配第一部分</li>
                    </ul>
                </ul>
                
                <p><b>常用正则表达式：</b></p>
                <ul>
                    <li>手机号：<code>1[3-9]\d{9}</code></li>
                    <li>身份证：<code>\d{17}[\dXx]</code></li>
                    <li>邮箱：<code>[\w.-]+@[\w.-]+\.\w+</code></li>
                    <li>银行卡号：<code>\d{16,19}</code></li>
                    <li>&lt; 数字 &gt; 格式：<code>&lt;\d+&gt;</code></li>
                </ul>
                
                <h2>参数设置</h2>
                <ul>
                    <li><b>马赛克大小</b>：1-50，值越大块越大</li>
                    <li><b>模糊强度</b>：1-20，值越大越模糊</li>
                    <li><b>OCR 识别</b>：用于扫描件/图片 PDF</li>
                </ul>
                
                <h2>多模式混合使用</h2>
                <ul>
                    <li>可以同时使用区域、前缀、正则</li>
                    <li>它们之间互不影响，会独立执行</li>
                    <li>一个规则可以覆盖多种情况</li>
                </ul>
            """
        else:
            return """
                <h1>📝 Rule Configuration</h1>
                
                <h2>Basic Info</h2>
                <ul>
                    <li><b>Rule Name</b>: For identifying and managing rules</li>
                    <li><b>Mask Type</b>: Choose the masking method</li>
                </ul>
                
                <h2>Page Range Settings</h2>
                <ul>
                    <li><b>Empty</b>: All pages</li>
                    <li><b>Single page</b>: e.g., "1" (Page 1)</li>
                    <li><b>Range</b>: e.g., "1-5" (Pages 1-5)</li>
                    <li><b>Mixed</b>: e.g., "1,3-5,8" (Pages 1, 3-5, 8)</li>
                </ul>
                
                <h2>Region Configuration</h2>
                <ul>
                    <li>Select regions directly in preview</li>
                    <li>Support multiple selected regions</li>
                    <li>Regions can be viewed in rule editor</li>
                </ul>
                
                <h2>Text Masking</h2>
                <h3>Prefix Masking</h3>
                <ul>
                    <li>Check "Enable Prefix Masking"</li>
                    <li>Add one or more prefixes</li>
                    <li>Set mask length (0=full cover)</li>
                </ul>
                
                <h3>Regex Masking</h3>
                <ul>
                    <li>Check "Enable Regex Masking"</li>
                    <li>Add one or more regex patterns</li>
                    <li>Test regex matching results</li>
                </ul>
                
                <h4>📋 Regex Pattern Examples</h4>
                <p><b>Example 1: Mask 12345450 in &lt;12345450&gt;551&lt;</b></p>
                <p>For text in format <code>&lt;number&gt;551&lt;</code>, to mask the number part:</p>
                <ul>
                    <li><b>Requirement</b>: Mask 12345450 in &lt;12345450&gt;551&lt;</li>
                    <li><b>Method 1: Match numbers after &lt;</b></li>
                    <ul>
                        <li>Regex pattern: <code>&lt;\d+&gt;</code> (matches &lt; followed by numbers)</li>
                        <li>Effect: Will mask the entire &lt;12345450&gt; region</li>
                    </ul>
                    <li><b>Method 2: If text is split into multiple words</b></li>
                    <ul>
                        <li>If &lt;12345450&gt;551&lt; is split into &lt;12345450&gt; and 551&lt;</li>
                        <li>Use: <code>&lt;\d+&gt;</code> to match the first part</li>
                    </ul>
                </ul>
                
                <p><b>Common Regex Patterns:</b></p>
                <ul>
                    <li>Phone: <code>1[3-9]\d{9}</code></li>
                    <li>ID: <code>\d{17}[\dXx]</code></li>
                    <li>Email: <code>[\w.-]+@[\w.-]+\.\w+</code></li>
                    <li>Bank Card: <code>\d{16,19}</code></li>
                    <li>&lt; Number &gt; format: <code>&lt;\d+&gt;</code></li>
                </ul>
                
                <h2>Parameter Settings</h2>
                <ul>
                    <li><b>Mosaic Size</b>: 1-50, larger = bigger blocks</li>
                    <li><b>Blur Strength</b>: 1-20, larger = more blur</li>
                    <li><b>OCR</b>: For scanned/image PDFs</li>
                </ul>
                
                <h2>Multi-mode Combination</h2>
                <ul>
                    <li>Can use regions, prefix, regex together</li>
                    <li>They work independently, no conflict</li>
                    <li>One rule can cover multiple cases</li>
                </ul>
            """
