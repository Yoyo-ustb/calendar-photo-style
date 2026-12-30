# Calendar Photo Style

这是一个用于生成月历风格照片的 Agent Skill。

给 Agent 一张照片和一个月份数字，它会在原图上叠加月历信息，同时保留原始图片的尺寸、裁切、色调和主体内容。

## 生成效果

- 左上角添加两位月份数字，例如 `08`
- 添加白色圆润手写体月份，例如 `August`
- 右上角添加年份
- 添加 `Sun Mon Tue Wed Thu Fri Sat` 星期行
- 添加真实 Gregorian 日历日期
- 自动判断横版和竖版排版
- 月份数字和星期颜色从照片风格中自动提取
- 优先选择灰绿、雾蓝、淡紫、沙色和奶白等 Ins 风颜色
- 自动避开红色和红橙色
- 自动检查文字与照片的对比度
- 颜色太接近时会尝试奶白、深灰绿、雾蓝或淡紫
- 不添加阴影、描边、发光效果或水印

## 仓库结构

```text
README.md
calendar-photo-style/
├── SKILL.md
├── README.md
├── references/
│   └── style-reference.md
└── scripts/
    ├── render_calendar.py
    └── validate_render.py
calendar-photo-style.zip
```

`calendar-photo-style.zip` 是可下载的部署包。压缩包内保留了顶层 `calendar-photo-style/` 目录，解压后可以直接复制到 Agent 项目的 `.cursor/skills/` 目录。

## 方式一  下载 ZIP 并部署

下载仓库里的 `calendar-photo-style.zip`，上传给 Agent，或者在本地解压：

```bash
unzip calendar-photo-style.zip
mkdir -p /path/to/your-project/.cursor/skills
cp -R calendar-photo-style /path/to/your-project/.cursor/skills/
```

也可以直接把 ZIP 交给 Agent，并发送：

```text
请解压我上传的 calendar-photo-style.zip，把其中的 calendar-photo-style/ 安装到当前项目的 .cursor/skills/ 目录。安装后读取 SKILL.md，确认 skill 可以调用，不要修改原图处理规则。
```

安装完成后，在 Agent 窗口中输入：

```text
$calendar-photo-style
```

## 方式二  从 GitHub 仓库部署

克隆仓库后，把根目录里的 skill 文件夹复制到你要使用的 Agent 项目：

```bash
git clone https://github.com/Yoyo-ustb/calendar-photo-style.git
cd calendar-photo-style
mkdir -p /path/to/your-project/.cursor/skills
cp -R calendar-photo-style /path/to/your-project/.cursor/skills/
python3 -m pip install Pillow
```

然后用 Codex 打开 `/path/to/your-project`，输入：

```text
$calendar-photo-style
```

上传照片并发送：

```text
使用 calendar-photo-style 处理我上传的照片。
月份是 8，年份是 2027。
请根据照片风格自动选择 Ins 风颜色，避免红色。
如果月份数字或星期颜色与背景太接近，请自动改用奶白、灰绿、雾蓝或淡紫等纯色。
保留原图尺寸、裁切、色调和主体内容。
请检查生成结果后输出 PNG 图片。
```

## 方式三  直接运行脚本

适合拥有 Shell 工具的本地 Agent 或自动化流程。

```bash
python3 -m pip install Pillow

python3 calendar-photo-style/scripts/render_calendar.py \
  --input ./photo.jpg \
  --month 8 \
  --year 2027 \
  --output ./photo-calendar-08.png
```

检查输出尺寸：

```bash
python3 calendar-photo-style/scripts/validate_render.py \
  --input ./photo.jpg \
  --output ./photo-calendar-08.png
```

## 提示词模板

### 基础用法

```text
请用这张图片生成 3 月月历图。
年份是 2027。
使用 calendar-photo-style，自动从照片提取 Ins 风月份颜色。
```

### 强调可读性

```text
请用这张图片生成 11 月月历图。
月份数字和星期必须清楚可见。
如果自动提取的颜色与背景太接近，请改用奶白、灰绿、雾蓝或淡紫色。
不要使用红色，不要添加阴影、描边、发光或水印。
```

### 横版照片

```text
这是横版照片，请使用 calendar-photo-style。
月份是 6，年份是 2027。
保持原图完整尺寸，把日期放在底部并适当拉开横向间距。
颜色根据照片自动选择，优先使用柔和的 Ins 风颜色。
```

### 手动指定颜色

```text
月份是 8。
月份数字和星期使用奶白色 #F7F3E8。
其他排版和原图处理遵循 calendar-photo-style。
```

## 字体说明

样例图片是栅格图，没有附带原始字体文件。脚本会优先寻找 `Noteworthy`、`Bradley Hand`、`Brush Script` 和 `Marker Felt`，并准备跨平台备用字体。

如果你拥有原始手写字体，可以这样指定：

```bash
python3 calendar-photo-style/scripts/render_calendar.py \
  --input ./photo.jpg \
  --month 8 \
  --year 2027 \
  --hand-font /path/to/your-handwriting-font.ttf \
  --output ./photo-calendar-08.png
```

提供原始字体文件后，月份手写字形会更加接近样例。

## 更新 Skill

```bash
git pull origin main
```

如果你修改了本地 skill：

```bash
git add .
git commit -m "Update calendar photo style skill"
git push
```

## 许可和使用提醒

使用他人的照片、字体和参考设计时，请确认你拥有相应的使用权限。仓库中的 skill 只负责图片排版和叠加处理。
