<img src=".\asset\image-20251124143447058.png"/>

[Polymer Database(PoLyInfo) - DICE :: National Institute for Materials Science (NIMS)](https://polymer.nims.go.jp/)

------



## 目录

[TOC]



## 简介

此项目旨在使用“模拟人类点击鼠标”想法来扒取polyinfo数据库中的相关材料数据。

**近期更新**

- 2025.11.24 创建此项目



**项目结构**

```nginx
polyinfo_extract                  # 项目根目录 (Root Directory)
├── README.md                     # 项目说明文档
├── data                          # 存放从网页抓取和复制粘贴的原始数据的文件夹 (Directory for raw extracted data)
│   ├── Dielectric ConstantAC1.md  # 原始数据文件示例 (Markdown 格式)
│   ├── Dielectric ConstantAC2.md  
│   └── Dielectric ConstantAC3.md  
│   └── ………………                   
├── data_process                   # 负责数据清洗、处理和格式转换的文件夹
│   ├── Dielectric ConstantAC1.csv # 从对应的 .md 文件中提取和清洗后得到的结构化数据文件示例 (CSV 格式)
│   ├── Dielectric ConstantAC2.csv 
│   ├── Dielectric ConstantAC3.csv 
│   ├── Merged_Dielectric_Data.csv # 最终合并所有结构化数据后的完整数据集
│   ├── extract_data.py            # 用于从原始 .md 文件中解析、清洗和提取数据，并转换为 .csv 格式的脚本
│   └── merge_csv.py               # 用于将 data_process 文件夹中所有单个 .csv 文件合并成一个总文件的脚本
├── extract_implement              # 负责具体屏幕操作和数据提取核心逻辑的文件夹
│   ├── captcha.png                # 验证码图像模板：用于 pyautogui 监测线程，判断是否出现验证码需要暂停
│   ├── click.png                  # 点击目标区域的原始图像模板：用于判断点击网页链接操作是否成功 (区域是否发生变化)
│   ├── imitate_mouse.py           # 核心自动化脚本，使用 PyAutoGUI 模拟鼠标键盘操作进行数据抓取
│   ├── next_page.png              # "下一页" 按钮图像模板：用于判断是否到达当前页面的底部并准备翻页
│   └── property.png               # 当鼠标点击到属性链接，则退回上一层
├── requirements.txt               # Python项目的依赖文件，列出项目所需的所有第三方库
└── tools                          # 辅助工具和调试脚本的文件夹 
    ├── temp.py                    # 临时脚本，例如用于快速截取屏幕模板 (截图) 或进行临时测试
    └── test.py                    # 调试脚本，例如用于查看当前鼠标的屏幕坐标 (定位)
```





## 特性

- **模拟人类操作**：未使用爬虫技术，被检测可能性小。polyinfo数据库禁止爬虫，否则可能导致封号

  <img src=".\asset\image-20251124143939619.png"/>

- **绝对坐标定位**：控制鼠标点击时使用绝对坐标，需要根据具体情况自定义坐标。
- **图像比对**：通过比对页面截图来检测页面变化，不依赖开发者工具。



## 效果展示

<img src=".\asset\1.gif" alt="1" style="zoom: 50%;" />

<img src=".\asset\1 (1).gif"/><img src=".\asset\1 (2).gif"/>     <img src=".\asset\1 (3).gif"/><img src=".\asset\1 (4).gif"/>



**解释：**

具体模拟操作逻辑在 `do_pages()` 模块

1. **进入页面：**
   
   - 程序启动时，首先关闭 Anaconda 窗口，然后自动点击浏览器图标，打开浏览器。
   - 随后，程序会将鼠标移动到浏览器的第一个标签页的位置并点击，打开第一个标签页（即 polyinfo 页面）。第一个gif所示。
   
   **页面导航：**
   
   - 程序进入 polyinfo 数据库页面后，会自动开始访问多个页面。通过循环，程序默认处理共计 607 个页面（可以自己指定数量）。每个页面一般有50条数据，每页会被细分为 5 个部分进行处理，确保全面覆盖每页的所有数据内容。
   
3. **页面操作：**
   - 在每一页的处理过程中，程序会执行一系列模拟鼠标点击操作：
     - 通过模拟鼠标拖动，将页面移动到顶部。然后再通过拖动**滚动条**移动到当前应该访问的页面部分（每个页面共50条数据，被分为5个部分）。
     - 进一步，通过点击右下角的**下移箭头**定位到当前应该访问的材料链接大概位置。
     - 鼠标移动到指定位置，并不断点击鼠标，如果前后页面未发生变化，则将鼠标y坐标向下移动10单位长度，直到页面变化为止。
   
4. **页面数据采集：**
   - 成功进入页面后，程序会开始复制页面内容。通过模拟鼠标拖动，选中页面中的内容，然后使用快捷键 `Ctrl + C` 复制选中的文本。
   - 然后，程序会移动鼠标打开指定的Markdown编辑器，并将复制的内容粘贴到该编辑器中（通过模拟键盘快捷键 `Ctrl + V` 实现）。
   
5. **返回上一层页面：**
   - 数据采集完成后，程序会移动鼠标至**返回上一层**位置并点击鼠标返回上一级。
   
6. **页面跳转与下一页：**
   - 在每个页面的全部数据(一般都是50条)都采集完成时，程序会移动鼠标点击到一个链接，进入一个页面，通过判断这个页面是否出现得知当前页面的所有数据是否处理完毕。
   - 然后程序会控制鼠标关闭新进入的页面，并点击第一个标签页进入polyinfo数据库页面。程序接着会控制鼠标点击**下移箭头**，使得页面移动到最后并点击**下一页**按钮。
   
7. **验证码检测与暂停：**
   - 程序中使用了多线程（`monitor_captcha`）来监测验证码的出现，确保主线程能够正常执行，而不会因为验证码出现而卡住程序。
   - 当验证码出现时，线程会暂停，直到用户手动处理完验证码并按下回车键后，程序才能继续执行。



## 快速体验

**环境安装**

使用如下命令：

```cmd
pip install -r requirements.txt
```



**使用**

使用项目中的imitate_mouse.py。具体如下：

首先进入具体代码目录：

```cmd
cd extract_implement
```



**运行程序：**

```python
python imitate_mouse.py
```



## 处理提取数据

爬取到的数据存储为markdown格式，如图所示：

<img src=".\asset\image-20251126151930992.png"/>



**处理过程如下：**

示例原始数据：

<img src=".\asset\image-20251126152129407.png"/>



1. **将所有的原始数据从markdown提取出来**

   ```python
   python extract_data.py
   ```

   示例结果如下：

   <img src=".\asset\image-20251126152103489.png"/>

   

2. **合并所有的csv文件，并根据PID去重**

   ```python
   python merge_csv.py
   ```

   <img src=".\asset\image-20251201162112814.png"/>

## 注意

代码编写是按照绝对坐标位置。故可能需要根据自己的页面布局调整坐标位置（修改do_pages函数内容）。可以使用画图工具查看坐标或者使用项目中test.py查看坐标位置