# AutoPost - Automated Content Publishing Platform

A Python-based automated content generation and multi-platform publishing system that supports video generation, AI copywriting, and one-click publishing across multiple social media platforms.

## 🎬 Demo Video

[![Watch the video](https://img.youtube.com/vi/gMc_221Q-uA/0.jpg)](https://www.youtube.com/watch?v=gMc_221Q-uA)

## ✨ Features

### 🎬 Video Generation
- **CapCut Integration**: Generate video drafts through Jimeng API
- **MoviePy Synthesis**: Automated video editing and compositing
- **Vivago AI**: AI-powered video generation
- **Video Editing**: FFmpeg video processing (reverse, merge, watermark removal)

### 🤖 AI Content Creation
- **Gemini API**: Google Gemini intelligent copywriting generation
- **Multi-language Support**: Automatic Chinese and English copywriting generation
- **Music Generation**: Tianpuyue AI music generation
- **Image Generation**: FLUX, SiliconFlow API support

### 📱 Multi-Platform Publishing Support
| Platform | Status | Description |
|----------|--------|-------------|
| X (Twitter) | ✅ | Media upload support |
| Facebook | ✅ | Reels video publishing |
| LinkedIn | ✅ | Professional content publishing |
| Instagram | ✅ | Phone Console integration |
| TikTok | ✅ | International TikTok |


### 🖥️ Web Management Interface
- **Visual Operations**: Flask-powered Web UI
- **Task Management**: Complete workflow control for video generation and publishing
- **Real-time Logs**: Real-time display of task execution status
- **Batch Operations**: One-click multi-platform publishing

## 🚀 Quick Start

### Requirements
- Python 3.11+
- Windows system (some features require Windows)
- Chrome browser

### Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration File

1. Copy `config.ini.example` to `config.ini`
2. Fill in account information and API keys for each platform:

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

### Start Web UI

```bash
# Start Flask web service
python web_ui_flask.py
```

The service will start at `http://127.0.0.1:5001`, and the browser will automatically open the management interface.

## 📁 Project Structure

```
AutoPost/
├── 📄 Core Publishing Module
│   ├── post_X.py               # X/Twitter publishing
│   ├── post_facebook.py        # Facebook publishing
│   ├── post_Linkedin.py        # LinkedIn publishing
│   └── ...
│
├── 🎬 Video Generation Module
│   ├── image2video_capcut.py   # CapCut video generation
│   ├── image2video_jimeng.py   # Jimeng video generation
│   ├── image2video_vivagoAi.py # Vivago AI video
│   └── video_editor_FFmpeg.py  # FFmpeg video editing
│
├── 🤖 AI API Module
│   ├── API_Gemini_cloudflare_proxy.py  # Gemini API
│   ├── API_FLUX.py             # FLUX image generation
│   ├── API_siliconflow.py      # SiliconFlow API
│   └── text2music_tianpuyue.py # Tianpuyue music generation
│
├── 📊 Content Processing
│   ├── content_strip.py        # Text processing tools
│   ├── get_title.py            # Title extraction
│   ├── crawler_wx_article.py   # WeChat article crawler
│   └── remove_watermark.py     # Watermark removal
│
├── 🌐 Web Interface
│   ├── web_ui_flask.py         # Flask main service
│   ├── post_webui.bat          # Launch script
│   └── templates/
│       └── index.html          # Web UI template
│
├── ⚙️ Configuration and Logs
│   ├── config.ini              # Configuration file (create manually)
│   ├── dp_configs.ini          # DrissionPage configuration
│   └── collection_log/         # Collection log directory
│
└── 📦 Other Tools
    ├── chrome_launcher.py      # Chrome launcher
    ├── daily_post.py           # Daily automatic publishing workflow
    └── stealth.min.js          # Browser stealth script
```

## 🔄 Workflow

### Method 1: Web UI Operations
1. Start `web_ui_flask.py`
2. Select material folder in browser
3. Select platforms for publishing
4. Click "Start Workflow" to execute tasks

### Method 2: Command Line Execution

```bash
# X/Twitter publishing
python post_X.py --collection "collection name"
```

### Method 3: Fully Automated Workflow

```bash
# Run complete daily publishing workflow
python daily_post.py
```

## ⚠️ Important Notes

1. **Account Security**: Securely manage passwords in configuration files, do not commit to Git
2. **Cookie Validity**: Some platforms require periodic Cookie updates
3. **Browser State**: Chrome browser state must be maintained when using DrissionPage
4. **Network Proxy**: Some platforms require proxy configuration for access
5. **File Paths**: Paths in the project use Windows absolute paths; modify if migrating


## 📄 License

This project is for learning and research purposes only. Do not use for commercial purposes.

## 🤝 Contribution

Pull requests and issues are welcome.

---

**⚠️ Disclaimer**: When using this tool, please comply with the terms of service of each platform. Users are solely responsible for any account bans or other issues caused by improper use.
