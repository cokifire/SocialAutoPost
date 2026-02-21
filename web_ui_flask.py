import os
import re
import subprocess
from flask import Flask, render_template, request, jsonify, Response
import json
import signal

app = Flask(__name__, template_folder='templates')
app.config['JSON_AS_ASCII'] = False

# Define paths based on the batch script
AUTOPOST_PATH = "E:\\Administrator\\OneDrive\\project\\AutoPost"
MONEYPRINTER_PATH = "E:\\Administrator\\OneDrive\\project\\MoneyPrinterTurbo"
PHONE_CONSOLE_PATH = "E:\\Administrator\\OneDrive\\project\\Phone_console"
SOCIAL_AUTO_UPLOAD_PATH = "E:\\Administrator\\OneDrive\\project\\social-auto-upload-main"
JIANYINGDRAFT_PATH = "E:\\Administrator\\OneDrive\\project\\pyJianYingDraft"
mpt_venv = "E:\\.venv(python3.11)\\Scripts\\activate"

# --- Global state ---
log_messages = []
chinese_post = ""
english_post = ""
process = None
stop_requested = False

# Compile a regular expression to remove ANSI escape codes (color codes)
ansi_escape = re.compile(r'\x1B[@-_][0-?]*[ -/]*[@-~]')

def run_process(command, cwd, venv_activate=None, extra_env=None):
    """Runs a command and yields its output line by line. Returns True on success, False on failure."""
    global process, stop_requested

    if stop_requested:
        return

    # Ensure the command is a list of strings
    if isinstance(command, str):
        command = command.split()

    # Force unbuffered output for python scripts
    if command[0] == "python":
        command.insert(1, "-u")

    yield 'data:' + json.dumps({'log': f"--- Running: {' '.join(command)} in {cwd} ---"}, ensure_ascii=False) + "\n\n"

    full_command = command
    if venv_activate:
        python_executable = os.path.join(os.path.dirname(venv_activate), 'python.exe')
        # The command already includes 'python -u', so we just replace 'python'
        full_command = [python_executable] + command[1:]

    # Prepare environment for the subprocess
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    # Force child process to use UTF-8 for stdout, fixing garbled text issues on Windows.
    env['PYTHONIOENCODING'] = 'utf-8'

    try:
        process = subprocess.Popen(
            full_command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',  # Use utf-8 for better compatibility
            bufsize=1,  # Line-buffered
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
            env=env
        )
        # Read output line by line
        for line in iter(process.stdout.readline, ''):  # pyright: ignore[reportOptionalMemberAccess]
            if stop_requested:
                break
            # We lose the ability to distinguish \r and \n for progress vs log,
            # so we'll treat every line as a log message.
            # rstrip() to remove trailing newline characters.
            log_line = ansi_escape.sub('', line.rstrip())
            if log_line: # Avoid sending empty updates
                yield f"data: {json.dumps({'log': log_line}, ensure_ascii=False)}\n\n"

        process.stdout.close()  # pyright: ignore[reportOptionalMemberAccess]
        return_code = process.wait()

        if stop_requested:
            yield f"data: {json.dumps({'log': '--- 用户已终止流程 ---', 'error': True, 'alert': '用户已手动终止。'}, ensure_ascii=False)}\n\n"
            return False

        if return_code != 0:
            error_msg = f"Error: Command `{' '.join(command)}` failed with code {return_code}"
            yield f"data: {json.dumps({'log': error_msg, 'error': True, 'alert': f'脚本 {command[-1]} 执行失败，流程已停止。'}, ensure_ascii=False)}\n\n"
            return False
            
        return True

    except Exception as e:
        error_msg = f"Exception while running command: {e}"
        yield f"data: {json.dumps({'log': error_msg, 'error': True, 'alert': f'执行 {command[-1]} 时发生异常，流程已停止。'}, ensure_ascii=False)}\n\n"
        return
    finally:
        process = None


def generate_video_flow(settings):
    """The video generation part of the workflow."""
    global chinese_post, english_post, stop_requested
    stop_requested = False
    # No need to clear here, it's a generator
    chinese_post = ""
    english_post = ""
    video_source_path = settings.get("video_source")

    if not video_source_path or not os.path.isdir(video_source_path):
        yield f"data: {json.dumps({'log': f'❌ 错误：视频素材文件夹路径无效或未提供: {video_source_path}', 'error': True, 'alert': '视频素材文件夹路径无效或未提供。'}, ensure_ascii=False)}\n\n"
        return

    # ═══════════════════════════════════════════════════════════════
    # 🎬 视频生成流程开始
    # ═══════════════════════════════════════════════════════════════
    yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╔════════════════════════════════════════════════════════════════╗'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '║                🎥 视频生成任务启动 🎥                          ║'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╚════════════════════════════════════════════════════════════════╝'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': f'📁 素材路径: {video_source_path}'}, ensure_ascii=False)}\n\n"

    tasks = settings.get("tasks", [])

    # Step 1: AutoPost - image2video_capcut.py
    if "image2video_capcut" in tasks:
        yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'┌─────────────────────────────────────────┐'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'│ 🤖 步骤 1: CapCut 生成视频              │'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'└─────────────────────────────────────────┘'}, ensure_ascii=False)}\n\n"
        success = yield from run_process(["python", "image2video_doubao_api.py", "--image_folder", video_source_path], JIANYINGDRAFT_PATH, venv_activate=mpt_venv)
        yield f"data: {json.dumps({'log': f'✅ CapCut 视频生成完成'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'───────────────────────────────────────────'}, ensure_ascii=False)}\n\n"
        if not success or stop_requested:
            yield f"data: {json.dumps({'log': '❌ CapCut 生成视频失败，终止流程'}, ensure_ascii=False)}\n\n"
            return

    # Step 2: pyJingYingDraft - generate_draft.py
    if "image2video_moviepy" in tasks:
        speech_rate = settings.get("speech_rate", "1")
        yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'┌─────────────────────────────────────────┐'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'│ 🎞️ 步骤 2: MoviePy 合成视频             │'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'│    语速设置: {speech_rate}x                         │'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'└─────────────────────────────────────────┘'}, ensure_ascii=False)}\n\n"
        yield from run_process(
            ["python", "generate_draft.py", "--speech_rate", speech_rate, "--image_folder", video_source_path],
            JIANYINGDRAFT_PATH, venv_activate=mpt_venv)
        yield f"data: {json.dumps({'log': f'✅ MoviePy 视频合成完成'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'───────────────────────────────────────────'}, ensure_ascii=False)}\n\n"
        if stop_requested: return

    # After generate_draft.py, read the generated text
    try:
        cn_post_path = r"E:\\Administrator\\Pictures\\rm-watermark\\origin\\article_cn.txt"
        en_post_path = r"E:\\Administrator\\Pictures\\rm-watermark\\origin\\article.txt"
        
        yield f"data: {json.dumps({'log': '📖 读取生成的文本文件...'}, ensure_ascii=False)}\n\n"
        
        with open(cn_post_path, 'r', encoding='utf-8') as f:
            chinese_post = f.read()
            yield f"data: {json.dumps({'log': f'  ✓ 中文文案读取成功 ({len(chinese_post)} 字符)'}, ensure_ascii=False)}\n\n"
            
        with open(en_post_path, 'r', encoding='utf-8') as f:
            english_post = f.read()
            yield f"data: {json.dumps({'log': f'  ✓ 英文文案读取成功 ({len(english_post)} 字符)'}, ensure_ascii=False)}\n\n"
            
        yield f"data: {json.dumps({'chinese_post': chinese_post, 'english_post': english_post}, ensure_ascii=False)}\n\n"
    except FileNotFoundError as e:
        yield f"data: {json.dumps({'log': f'⚠️ 未找到生成的文本文件: {e}'}, ensure_ascii=False)}\n\n"

    # ═══════════════════════════════════════════════════════════════
    # 🎉 视频生成任务完成
    # ═══════════════════════════════════════════════════════════════
    yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╔════════════════════════════════════════════════════════════════╗'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '║              🎊 视频生成任务已完成 🎊                          ║'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╚════════════════════════════════════════════════════════════════╝'}, ensure_ascii=False)}\n\n"


def get_platform_emoji(platform):
    """Get emoji for each platform."""
    emojis = {
        "YouTube": "📺",
        "WeChat": "💬",
        "Kuaishou": "🎬",
        "Baijiahao": "📰",
        "Xiaohongshu": "📕",
        "Taobao": "🛒",
        "Douyin": "🎵",
        "TikTok": "🎵",
        "LinkedIn": "💼",
        "Twitter": "🐦",
        "FB_Ins": "📷"
    }
    return emojis.get(platform, "📱")


def publish_video_flow(settings):
    """The video publishing part of the workflow."""
    global stop_requested
    stop_requested = False

    collection = settings.get("collection", "建筑艺术")
    
    # ═══════════════════════════════════════════════════════════════
    # 🎥 视频发布流程开始
    # ═══════════════════════════════════════════════════════════════
    yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╔════════════════════════════════════════════════════════════════╗'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '║                🎬 视频批量发布任务启动 🎬                      ║'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╚════════════════════════════════════════════════════════════════╝'}, ensure_ascii=False)}\n\n"
    
    if collection:
        yield f"data: {json.dumps({'log': f'📂 发布合集: {collection}'}, ensure_ascii=False)}\n\n"

    # Step 2: post YouTube
    if settings.get("platform_YouTube"):
        emoji = get_platform_emoji("YouTube")
        yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'┌─────────────────────────────────────────┐'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'│ {emoji} 开始发布 YouTube                    │'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'└─────────────────────────────────────────┘'}, ensure_ascii=False)}\n\n"
        success = yield from run_process(["python", "youtube.py"], MONEYPRINTER_PATH, venv_activate=mpt_venv)
        yield f"data: {json.dumps({'log': f'✅ YouTube 发布任务完成'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'───────────────────────────────────────────'}, ensure_ascii=False)}\n\n"
        if not success or stop_requested:
            yield f"data: {json.dumps({'log': '❌ 由于上传失败，终止后续发布流程'}, ensure_ascii=False)}\n\n"
            return

    # Step 3: Social Auto Upload
    social_env = {"PYTHONPATH": SOCIAL_AUTO_UPLOAD_PATH}
    upload_map = {
        "WeChat": "uploader/tencent_uploader/main.py",
        "Kuaishou": "uploader/ks_uploader/main.py",
        "Baijiahao": "uploader/baijiahao_uploader/main.py",
        "Xiaohongshu": "uploader/xiaohongshu_uploader/main.py",        
        "Taobao": "uploader\\taobao_uploader\\main.py",
        "Douyin": "uploader\\douyin_uploader\\main.py",
        "TikTok": "uploader\\tk_uploader\\main_AdsBrowser.py",
        "LinkedIn": "uploader\\linkedin_uploader\\main.py",        
    }
    for platform, script in upload_map.items():
        if settings.get(f"platform_{platform}"):
            emoji = get_platform_emoji(platform)
            yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'┌─────────────────────────────────────────┐'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'│ {emoji} 开始发布 {platform:<17}        │'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'└─────────────────────────────────────────┘'}, ensure_ascii=False)}\n\n"
            success = yield from run_process(["python", os.path.join(SOCIAL_AUTO_UPLOAD_PATH, script), "--collection", collection],
                                   SOCIAL_AUTO_UPLOAD_PATH, extra_env=social_env)
            yield f"data: {json.dumps({'log': f'✅ {platform} 发布任务完成'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'───────────────────────────────────────────'}, ensure_ascii=False)}\n\n"
            if not success or stop_requested:
                yield f"data: {json.dumps({'log': '❌ 由于上传失败，终止后续发布流程'}, ensure_ascii=False)}\n\n"
                return

    # Step 4: Auto-post
    autopost_env = {"PYTHONPATH": AUTOPOST_PATH}
    upload_map = {
        "Twitter": "post_X.py",        
    }
    for platform, script in upload_map.items():
        if settings.get(f"platform_{platform}"):
            emoji = get_platform_emoji(platform)
            yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'┌─────────────────────────────────────────┐'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'│ {emoji} 开始发布 {platform:<17}        │'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'└─────────────────────────────────────────┘'}, ensure_ascii=False)}\n\n"
            cmd = ["python", os.path.join(AUTOPOST_PATH, script), "--collection", collection]
            success = yield from run_process(cmd, AUTOPOST_PATH, extra_env=autopost_env)
            yield f"data: {json.dumps({'log': f'✅ {platform} 发布任务完成'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'log': f'───────────────────────────────────────────'}, ensure_ascii=False)}\n\n"
            if not success or stop_requested:
                yield f"data: {json.dumps({'log': '❌ 由于上传失败，终止后续发布流程'}, ensure_ascii=False)}\n\n"
                return
            
    # Step 5: Phone_console
    pc_venv = os.path.join(PHONE_CONSOLE_PATH, ".venv", "Scripts", "activate")
    if settings.get("platform_FB_Ins"):
        emoji = get_platform_emoji("FB_Ins")
        yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'┌─────────────────────────────────────────┐'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'│ {emoji} 开始发布 Facebook & Instagram       │'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'└─────────────────────────────────────────┘'}, ensure_ascii=False)}\n\n"
        success = yield from run_process(["python", "post_u2.py"], PHONE_CONSOLE_PATH, venv_activate=pc_venv)
        yield f"data: {json.dumps({'log': f'✅ Facebook & Instagram 发布任务完成'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'log': f'───────────────────────────────────────────'}, ensure_ascii=False)}\n\n"
        if not success or stop_requested:
            yield f"data: {json.dumps({'log': '❌ 由于上传失败，终止后续发布流程'}, ensure_ascii=False)}\n\n"
            return

    # ═══════════════════════════════════════════════════════════════
    # 🎉 所有视频发布任务完成
    # ═══════════════════════════════════════════════════════════════
    yield f"data: {json.dumps({'log': ''}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╔════════════════════════════════════════════════════════════════╗'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '║              🎊 所有视频发布任务已完成 🎊                      ║'}, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps({'log': '╚════════════════════════════════════════════════════════════════╝'}, ensure_ascii=False)}\n\n"


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate-video', methods=['GET'])
def generate_video_route():
    settings_str = request.args.get('settings', '{}')
    settings = json.loads(settings_str)
    return Response(generate_video_flow(settings), mimetype='text/event-stream')


@app.route('/publish-video', methods=['GET'])
def publish_video_route():
    settings_str = request.args.get('settings', '{}')
    settings = json.loads(settings_str)
    return Response(publish_video_flow(settings), mimetype='text/event-stream')


@app.route('/stop-process', methods=['POST'])
def stop_process_route():
    global process, stop_requested
    stop_requested = True
    if process:
        try:
            # Add check for process.pid existence before accessing
            if hasattr(process, 'pid') and process.pid:
                os.kill(process.pid, signal.CTRL_BREAK_EVENT)
                return jsonify({"status": "termination signal sent"})
            else:
                return jsonify({"status": "process has no valid PID", "error": "Process not running"}), 400
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "no active process", "error": "No process to terminate"}), 404


@app.route('/get-status')
def get_status():
    return jsonify({
        'logs': log_messages,
        'chinese_post': chinese_post,
        'english_post': english_post
    })


if __name__ == '__main__':
    import webbrowser
    import threading

    def open_browser():
        # Use 127.0.0.1 as host is '0.0.0.0'
        webbrowser.open_new("http://127.0.0.1:5001")

    # Prevent browser from opening twice in debug mode
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        threading.Timer(1.25, open_browser).start()

    app.run(debug=True, threaded=True, host='0.0.0.0', port=5001)
