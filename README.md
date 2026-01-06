<img src=".\asset\0.png"/>

[Polymer Database(PoLyInfo) - DICE :: National Institute for Materials Science (NIMS)](https://polymer.nims.go.jp/)

------



## 目录

[TOC]



## 简介

此项目旨在使用"模拟人类点击鼠标"想法来扒取polyinfo数据库中的相关材料数据。

**近期更新**

- 2025.12.31 优化数据处理流程，将extract.py功能集成到utils.py，支持动态属性名称
- 2025.12.30 支持自适应选择"下一页"按钮坐标，避免页码进度变动时导致的"硬编码"失效
- 2025.12.29 优化SIFT验证码检测算法
- 2025.12.28 优化数据提取功能，完成从"粗加工(Ctrl + A 提取的整个网页)"->"精加工(md to csv，支持多文件合并和图像处理)"
- 2025.12.27 重构计算机模拟操作爬虫逻辑



**项目结构**

```bash
PolyInfoCrawl/                    # 项目根目录
├── src/                          # 源代码目录
│   ├── main.py                   # 主自动化脚本 - 模拟鼠标操作采集数据
│   ├── extract.py                # 旧版数据提取脚本（功能已整合到utils.py）
│   ├── utils.py                  # 工具函数集 - 坐标获取、数据处理、数据提取等
│   └── resources/                # 资源文件目录
│       ├── captcha.png           # 验证码检测模板
│       └── next_button.png       # 下一页按钮模板
├── data/                         # 数据目录
│   ├── raw/                      # 原始数据（按属性名命名的Markdown文件）
│   │   ├── Dielectric_constant_AC.md
│   │   ├── ...
│   └── processed/                # 处理后的结构化数据
│       ├── Dielectric_constant_AC.csv
│       └── ...
├── asset/                        # 资源图片目录
│   ├── 0.png                     # 项目示意图
│   └── 1.gif                     # 操作演示动图
├── tests/                        # 测试文件目录
│   ├── test_feasisble.py         # 可行性测试脚本
│   ├── test_md_num.py            # Markdown序号测试脚本
│   └── tmp/                      # 临时测试文件
│       ├── 1.md                  # 测试用Markdown文件
│       └── ...
├── README.md                     # 项目说明文档
└── requirements.txt              # Python依赖包列表
```

### 特性

- **模拟人类操作**：未使用爬虫技术，被检测可能性小。polyinfo数据库禁止爬虫，否则可能导致封号

- **绝对坐标定位**：控制鼠标点击时使用绝对坐标，需要根据具体情况自定义坐标。
- **图像比对**：通过比对页面截图来检测验证码出现，不依赖开发者工具。
- **多线程监控**：使用独立线程监测验证码和ESC键，确保主流程不被阻塞
- **即时退出**：支持ESC键即时终止程序，即使在长时间等待中也能立即退出
- **无障碍滚动**：使用右键拖动方式（先向下后向上）实现页面滚动，兼容无障碍操作
- **窗口智能切换**：通过鼠标点击固定坐标实现浏览器和Typora窗口的可靠切换



### 效果展示

<img src=".\asset\1.gif" alt="1" style="zoom: 50%;" />


**解释：**

具体模拟操作逻辑在 `do_pages()` 模块

1. **进入页面：**

   - 程序启动时，首先关闭 Anaconda 窗口，然后自动点击浏览器图标，打开浏览器。
   - 随后，程序会将鼠标移动到浏览器的第一个标签页的位置并点击，打开第一个标签页（即 polyinfo 页面）。第一个gif所示。

2. **页面数据采集：**
   - 程序进入 polyinfo 数据库页面后，会自动开始访问多个页面。通过循环，程序默认处理共计 30 个页面（可以自己指定数量）。
   - 在每一页的处理过程中，程序会执行以下操作：
     - 使用 `Ctrl + A` 全选页面内容，然后使用 `Ctrl + C` 复制选中的文本
     - 鼠标点击 Typora 编辑器窗口，使用 `Ctrl + V` 将复制的内容粘贴到 Typora 中
     - 按两次回车键确保内容分隔，鼠标点击图标切换回浏览器窗口

3. **页面滚动与导航：**
   - 在每页数据采集完成后，如果不是最后一页，程序会：
     - 随机点击页面，避免因为"Ctrl+A"蓝屏导致的"next_button.png"识别错误
     - 点击"下一页"按钮，并等待新页面加载

4. **验证码检测与暂停：**
   - 程序中使用了多线程（`monitor_captcha`）来监测验证码的出现，确保主线程能够正常执行，而不会因为验证码出现而卡住程序。
   - 当验证码出现时，线程会暂停，直到用户手动处理完验证码并按下回车键后，程序才能继续执行。
   - 若发现运行过程有问题时，按下ESC键，程序会立即终止


## 快速体验

**工作流示例：**

```bash
# 安装环境
pip install -r requirements.txt

# 1.计算机自动化数据采集(仅限Windows系统操作)
python src/main.py

# 2. 获取鼠标当前位置（用于调试坐标）
python src/utils.py get_pos

# 3. 设置环境变量当前提取的属性名 property（Windows cmd中用set）
export property=Dielectric_constant_AC

# 4. 将分页的Markdown转换为连续的条目
# 示例：python src/utils.py a2roll <输入文件>
python src/utils.py a2roll tests/tmp/1.md

# 5. 从Markdown文件中提取结构化数据到CSV
# 示例：python src/utils.py extract
python src/utils.py extract
```

**提取的数据字段：**
1. **材料ID**：PID / COID / BDID / CUID
2. **IUPAC名称**：基于IUPAC的材料标准化学名称
3. **CU formula**：化学单元公式
4. **Molecular Structure Diagram**：Base64编码的图片（多个图片用 `//` 分隔）
5. **Property Feature**：Median（中位数）、Mode（众数）、Variance（方差）

## 注意

因为验证码检测程序的原理是检测固定位置的像素点，故程序运行中，不能随意切换页面
为避免无法正常结束，需修改do_pages()的处理页面"total_pages"
代码编写是按照绝对坐标位置。故可能需要根据自己的页面布局调整坐标位置（修改do_pages函数内容）。可以使用画图工具或者项目中 `get_pos()` 函数查看坐标位置：

```bash
python src/utils.py get_pos
```