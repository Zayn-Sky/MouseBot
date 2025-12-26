<img src=".\asset\0.png"/>

[Polymer Database(PoLyInfo) - DICE :: National Institute for Materials Science (NIMS)](https://polymer.nims.go.jp/)

------



## 目录

[TOC]



## 简介

此项目旨在使用“模拟人类点击鼠标”想法来扒取polyinfo数据库中的相关材料数据。

**近期更新**

- 2025.11.24 创建此项目



**项目结构**

```bash
polyinfo_extract                    # 项目根目录 (Root Directory)
├── README.md                       # 项目说明文档
├── data/                           # 数据目录 (统一管理所有数据相关文件)
│   ├── raw/                        # 原始数据 (从网页复制粘贴的Markdown文件)
│   │   ├── dielectric_constant_ac1.md
│   │   ├── dielectric_constant_ac2.md
│   │   └── dielectric_constant_ac3.md
│   ├── processed/                  # 对应的.md文件中提取和清洗后的.csv结构化数据
│   │   ├── dielectric_constant_ac1.csv
│   │   ├── dielectric_constant_ac2.csv
│   │   ├── dielectric_constant_ac3.csv
│   │   └── merged/                 # 合并后的最终数据
│   │       └── Merged_Dielectric_Data.csv
│   └── scripts/                    # 数据处理脚本
│       ├── extract_data.py         # 从.md提取到.csv
│       └── merge_csv.py            # 将processed文件夹中所有.csv文件合并的脚本
├── src                             # 负责具体屏幕操作和数据提取核心逻辑的文件夹
│   ├── resources/                  # 图像模板 (用于图像比对)
│   │   ├── captcha.png             # 验证码图像模板：用于 pyautogui 监测线程，判断是否出现验证码需要暂停
│   │   ├── click.png               # 点击目标区域的原始图像模板：用于判断点击网页链接操作是否成功 (区域是否发生变化)
│   │   ├── next_page.png           # "下一页" 按钮图像模板：用于判断是否到达当前页面的底部并准备翻页
│   │   ├── property.png            # 当鼠标点击到属性链接，则退回上一层
│   ├── main.py                     # 核心自动化脚本，使用 PyAutoGUI 模拟鼠标键盘操作进行数据抓取
│   ├── human_mouse.py              # 模拟人类鼠标操作的工具类
│   └── scraper.py                  # Selenium爬虫（备用方案）
├── requirements.txt                # Python项目的依赖文件，列出项目所需的所有第三方库
└── tools                           # 辅助工具和调试脚本的文件夹 
    ├── temp.py                     # 临时脚本，例如用于快速截取屏幕模板 (截图) 或进行临时测试
    └── test.py                     # 调试脚本，例如用于查看当前鼠标的屏幕坐标 (定位)
```





## 特性

- **模拟人类操作**：未使用爬虫技术，被检测可能性小。polyinfo数据库禁止爬虫，否则可能导致封号

**<span style="color:red">Mass downloading of data is prohibited</span>**

<span style="color:red">Web scraping of data is prohibited!</span>
<span style="color:red">The acquisition of large amounts of data, whether by manual or mechanical means, is prohibited by the MatNavi Service Terms of Use.</span>
<span style="color:red">User accounts will be suspended when there is a possibility of data access that is deemed to be a violation.</span>
<span style="color:red">Please comply with the terms of use, as the MatNavi database service will no longer be viable.</span>

- **绝对坐标定位**：控制鼠标点击时使用绝对坐标，需要根据具体情况自定义坐标。
- **图像比对**：通过比对页面截图来检测页面变化，不依赖开发者工具。


## 效果展示

<img src=".\asset\1.gif" alt="1" style="zoom: 50%;" />

<img src=".\asset\1_1.gif"/><img src=".\asset\1_2.gif"/>     <img src=".\asset\1_3.gif"/><img src=".\asset\1_4.gif"/>



**解释：**

具体的人类模拟操作逻辑实现在 `src/main.py` 文件的 `do_pages()` 函数中。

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
```bash
1. 安装依赖
pip install -r requirements.txt

2. 运行程序（在项目根目录）
python src/main.py
```


## 处理提取数据

爬取到的数据存储为markdown格式，每个文件包含多个聚合物信息块，格式如下：

```markdown
Polymer Information

### 聚合物名称

#### CU Chemical Structure

![img](data:image/png;base64,...)

#### Information:

| Polymer ID(PID):            | P010001                                                      |
| --------------------------- | ------------------------------------------------------------ |
| IUPAC structure based name: | poly(methylene)                                              |
| IUPAC source based name:    | polyethene poly(diazomethane)                                |
| Other name:                 | polyethylene poly(ethylene)                                  |
| Abbreviation:               | PE                                                           |
| Polymer Class:              | Polyolefins                                                  |
| CU formula:                 | CH2                                                          |
| Formula weight(FW):         | 14.03                                                        |
| Smiles:                     | *C*                                                          |
```

**处理过程如下：**

### 1. 从Markdown提取结构化数据

使用 `extract_data.py` 脚本从原始 `.md` 文件中提取聚合物的结构化数据到 `.csv` 格式。

**注意：** 当前 `extract_data.py` 脚本配置为处理 `dielectric_constant_ac3.md` 文件。

**提取的字段包括：**
- Polymer ID(PID) - 聚合物唯一标识符
- IUPAC structure based name - IUPAC结构命名
- IUPAC source based name - IUPAC来源命名
- Other name - 其他名称
- Abbreviation - 缩写
- Polymer Class - 聚合物类别
- CU formula - 化学式
- Formula weight(FW) - 分子量
- Smiles - SMILES表示
- img - 化学结构图（base64编码）

**运行命令：**
```bash
python data/scripts/extract_data.py
```

### 2. 合并CSV文件并去重

使用 `merge_csv.py` 脚本合并所有提取的CSV文件，并根据Polymer ID(PID)去重。

**运行命令：**
```bash
python data/scripts/merge_csv.py
```

**处理结果：**
脚本自动查找 `data/processed/` 目录下所有 `dielectric_constant_ac*.csv` 文件，合并后根据Polymer ID(PID)去重，生成最终数据集 `data/processed/merged/Merged_Dielectric_Data.csv`。

合并过程包括：
1. 查找匹配的CSV文件
2. 读取并合并所有数据
3. 根据Polymer ID(PID)去重
4. 保存合并后的完整数据集

## 注意

代码编写是按照绝对坐标位置。故可能需要根据自己的页面布局调整坐标位置（修改do_pages函数内容）。可以使用画图工具查看坐标或者使用项目中test.py查看坐标位置