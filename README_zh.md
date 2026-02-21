# AutoPost - 自动化内容发布平台

一个基于 Python 的自动化内容生成与多平台发布系统，支持视频生成、AI 文案创作和多社交媒体平台一键发布。


## ✨ 功能特性

### 🎬 视频生成
- **CapCut 集成**: 通过即梦 API 生成视频草稿
- **MoviePy 合成**: 自动化视频剪辑与合成
- **Vivago AI**: AI 驱动的视频生成
- **视频编辑**: FFmpeg 视频处理（倒放、合并、水印去除）

### 🤖 AI 内容创作
- **Gemini API**: Google Gemini 智能文案生成
- **多语言支持**: 中英文文案自动生成
- **音乐生成**: 天谱云 AI 音乐生成
- **图像生成**: FLUX、SiliconFlow API 支持

### 📱 多平台发布支持
| 平台 | 状态 | 说明 |
|------|------|------|
| 抖音 (Douyin) | ✅ | 支持合集选择 |
| 淘宝 (Taobao) | ✅ | 光合平台视频发布 |
| 微信视频号 | ✅ | 支持合集和位置设置 |
| X (Twitter) | ✅ | 支持媒体上传 |
| Facebook | ✅ | Reels 视频发布 |
| LinkedIn | ✅ | 专业内容发布 |
| Instagram | ✅ | 通过 Phone Console |
| YouTube | ✅ | 视频上传 |
| TikTok | ✅ | 国际版抖音 |
| 快手 (Kuaishou) | ✅ | 短视频发布 |
| 百家号 (Baijiahao) | ✅ | 百度内容平台 |
| 小红书 (Xiaohongshu) | ✅ | 生活方式分享 |

### 🖥️ Web 管理界面
- **可视化操作**: Flask 驱动的 Web UI
- **任务管理**: 视频生成与发布的完整流程控制
- **实时日志**: 任务执行状态实时展示
- **批量操作**: 多平台一键发布


## 🎬 视频演示

[![观看视频](https://img.youtube.com/vi/gMc_221Q-uA/0.jpg)](https://www.youtube.com/watch?v=gMc_221Q-uA)


## 🚀 快速开始

### 环境要求
- Python 3.11+
- Windows 系统（部分功能依赖 Windows 环境）
- Chrome 浏览器

### 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 配置文件

1. 复制 `config.ini.example` 为 `config.ini`
2. 填写各平台的账号信息和 API 密钥：

```ini
[API_KEYS]
Gemini_API_KEY = your_gemini_api_key
huggingface_API_KEY = your_huggingface_key
tianpuyue_API_KEY = your_tianpuyue_key
siliconflow_api_key = your_siliconflow_key

[FACEBOOK]
id = your_email
pwd = your_password

[X]
id = your_username
pwd = your_password

[Linkedin]
id = your_email
pwd = your_password

[douyin]
id = your_phone
pwd = your_password

[taobao]
id = your_phone
pwd = your_password
```

### 启动 Web UI

```bash
# 启动 Flask Web 服务
python web_ui_flask.py
```

服务将在 `http://127.0.0.1:5001` 启动，浏览器会自动打开管理界面。

## 📁 项目结构

```
AutoPost/
├── 📄 核心发布模块
│   ├── post_douyin.py          # 抖音发布
│   ├── post_taobao.py          # 淘宝发布
│   ├── post_wechat.py          # 微信视频号发布
│   ├── post_X.py               # X/Twitter 发布
│   ├── post_facebook.py        # Facebook 发布
│   ├── post_Linkedin.py        # LinkedIn 发布
│   └── ...
│
├── 🎬 视频生成模块
│   ├── image2video_capcut.py   # CapCut 视频生成
│   ├── image2video_jimeng.py   # 即梦视频生成
│   ├── image2video_vivagoAi.py # Vivago AI 视频
│   └── video_editor_FFmpeg.py  # FFmpeg 视频编辑
│
├── 🤖 AI API 模块
│   ├── API_Gemini_cloudflare_proxy.py  # Gemini API
│   ├── API_FLUX.py             # FLUX 图像生成
│   ├── API_siliconflow.py      # SiliconFlow API
│   └── text2music_tianpuyue.py # 天谱云音乐生成
│
├── 📊 内容处理
│   ├── content_strip.py        # 文本处理工具
│   ├── get_title.py            # 标题提取
│   ├── crawler_wx_article.py   # 微信文章爬虫
│   └── remove_watermark.py     # 水印去除
│
├── 🌐 Web 界面
│   ├── web_ui_flask.py         # Flask 主服务
│   ├── post_webui.bat          # 启动脚本
│   └── templates/
│       └── index.html          # Web UI 模板
│
├── ⚙️ 配置与日志
│   ├── config.ini              # 配置文件（需自行创建）
│   ├── dp_configs.ini          # DrissionPage 配置
│   └── collection_log/         # 采集日志目录
│
└── 📦 其他工具
    ├── chrome_launcher.py      # Chrome 启动器
    ├── daily_post.py           # 每日自动发布流程
    └── stealth.min.js          # 浏览器隐身脚本
```

## 🔄 工作流程

### 方式一：Web UI 操作
1. 启动 `web_ui_flask.py`
2. 在浏览器中选择素材文件夹
3. 选择需要发布的平台
4. 点击"开始流程"执行任务

### 方式二：命令行执行

```bash
# 抖音发布
python post_douyin.py --collection "建筑艺术"

# 淘宝发布
python post_taobao.py --video "path/to/video.mp4"

# 微信发布
python post_wechat.py

# X/Twitter 发布
python post_X.py --collection "建筑艺术"
```

### 方式三：全自动流程

```bash
# 运行完整的每日发布流程
python daily_post.py
```

## ⚠️ 注意事项

1. **账号安全**: 配置文件中的密码请妥善保管，不要提交到 Git
2. **Cookie 有效期**: 部分平台需要定期更新 Cookie
3. **浏览器状态**: 使用 DrissionPage 时需要保持 Chrome 浏览器状态
4. **网络代理**: 部分平台需要配置代理才能访问
5. **文件路径**: 项目中的路径为 Windows 绝对路径，如需迁移请修改

## 🛠️ 依赖项目

本项目依赖以下外部项目：

- [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) - 视频生成
- [social-auto-upload](https://github.com/dreammis/social-auto-upload) - 多平台上传
- [pyJianYingDraft](https://github.com/Jeffrey-deng/pyJianYingDraft) - 剪映草稿生成

## 📄 开源协议

本项目仅供学习研究使用，请勿用于商业用途。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request。

---

**⚠️ 免责声明**: 使用本工具请遵守各平台的使用条款，因违规使用造成的账号封禁等问题由使用者自行承担。
