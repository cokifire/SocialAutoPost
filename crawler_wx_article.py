"""建筑微信相册文章爬虫"""
import os
import re
import argparse
import asyncio
from io import BytesIO
from urllib.parse import urlparse, urljoin
from playwright.async_api import async_playwright
from PIL import Image  
from chrome_launcher import ChromeProfileLauncher
from playwright_stealth import Stealth

# 常量配置
ALBUM_PAGE = (
    "https://mp.weixin.qq.com/mp/appmsgalbum"
    "?__biz=Mzk0NDY5Mjg2MQ=="
    "&action=getalbum"
    "&album_id=3451640736695926791"
)
OUTDIR = r"H:\wx_articles"  # 下载内容保存目录
MIN_WIDTH, MIN_HEIGHT = 600, 600  # 图片最小尺寸
DOWNLOAD_RECORD = os.path.join(OUTDIR, "downloaded.txt")  # 已下载记录文件

def clean_filename(name: str) -> str:
    """
    清理文件名中的非法字符
    """
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()

def load_downloaded():
    """
    加载已下载文章的 msgid 集合，用于去重
    """
    seen = set()
    if os.path.exists(DOWNLOAD_RECORD):
        with open(DOWNLOAD_RECORD, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(",", 1)
                if parts:
                    seen.add(parts[0])
    return seen

def save_record(msgid: str, url: str):
    """
    保存已下载文章的 msgid 和 url 到记录文件
    """
    with open(DOWNLOAD_RECORD, "a", encoding="utf-8") as f:
        f.write(f"{msgid},{url}\n\n")

async def scrape_all_articles(page):
    """
    无限滚动页面并拦截 appmsgalbum 响应，收集所有文章元信息
    返回：按出现顺序的 dict-list
    """
    seen_ids = set()
    results = []

    async def on_response(resp):
        # 拦截微信相册接口响应，解析文章列表
        try:
            if resp.status != 200:
                return
            if "appmsgalbum" in resp.url and resp.headers.get("content-type","").startswith("application/json"):
                data = await resp.json()
                for item in data.get("getalbum_resp", {}).get("article_list", []):
                    # 确保 item 是字典类型
                    if not isinstance(item, dict):
                        continue
                    mid = item.get("msgid")
                    if mid and mid not in seen_ids:
                        seen_ids.add(mid)
                        results.append({
                            "msgid": mid,
                            "title": item.get("title",""),
                            "url": item.get("url","")
                        })
        except Exception as e:
            raise RuntimeError(f"Error processing response {resp.url}: {e}")
        
    page.on("response", on_response)

    await page.goto(ALBUM_PAGE, wait_until="networkidle")
    last = 0
    while True:
        # 滚动到底部，触发懒加载
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(1.0)
        if len(results) == last:
            await asyncio.sleep(1.0)
            if len(results) == last:
                break
        last = len(results)

    return results

async def download_article(context, art, seen_msgids):
    """
    下载单篇文章正文和图片
    context: 浏览器上下文
    art: 文章元信息 dict
    seen_msgids: 已下载 msgid 集合
    """
    mid, title, href = art["msgid"], art["title"], art["url"]
    if mid in seen_msgids:
        return False

    page = await context.new_page()
    url = href.split("#")[0].replace("http://", "https://")
    await page.goto(url, wait_until="domcontentloaded")
    await asyncio.sleep(2)
    # 触发所有 img.src，确保图片加载
    await page.evaluate("""
    () => {
        document.querySelectorAll('[role="img"][aria-label="插图"] img').forEach(img => {
            const src = img.dataset.src || img.getAttribute('src');
            if (src) img.src = src;
        });
    }
    """)
    await page.wait_for_load_state("commit")

    # 下载正文中的图片
    imgs = page.locator('[role=img][aria-label=插图] img')
    total = await imgs.count()
    
    if total < 5:   # 图片数量过滤，不足5张则跳过，并记录到下载记录
        await page.close()
        print(f"✘ ({mid})跳过下载  → 图片数量只有 {total} 张")
        save_record(mid, href)
        return False
    
    folder = os.path.join(OUTDIR, clean_filename(title))
    os.makedirs(folder, exist_ok=True)
    saved = 0
    for i in range(total):
        src = await imgs.nth(i).get_attribute("currentSrc") or await imgs.nth(i).get_attribute("src")
        if not src: continue
        img_url = src if src.startswith("http") else ("https:" + src if src.startswith("//") else urljoin(url, src))
        try:
            r = await page.request.get(img_url, headers={"Referer": url})
            body = await r.body()
            im = Image.open(BytesIO(body))
            w,h = im.size
            if w < MIN_WIDTH or h < MIN_HEIGHT:
                continue
            ext = os.path.splitext(urlparse(img_url).path)[1] or ".jpg"
            with open(os.path.join(folder, f"img_{saved+1}{ext}"), "wb") as fd:
                fd.write(body)
            saved += 1
        except:
            continue
    
    # 检查实际保存的图片数量，不足5张则删除并跳过
    if saved < 5:
        await page.close()
        import shutil
        shutil.rmtree(folder)
        print(f"✘ ({mid})删除已下载图片  → 实际有效图片只有 {saved} 张")
        save_record(mid, href)
        return False
        
    # 抽取正文内容
    paras = await page.locator("#js_image_desc").all_inner_texts()
    lines = [p.strip() for p in paras if p.strip()]
    with open(os.path.join(folder, "content.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(lines))

    await page.close()
    print(f"  ✔ 已下载 ({mid}) → 文本{len(lines)}行，图片{saved}张")
    save_record(mid, href)
    return True

async def main(limit):
    """
    主流程：抓取所有文章元信息，依次下载 limit 篇新文章
    """
    os.makedirs(OUTDIR, exist_ok=True)
    seen_msgids = load_downloaded()
    print(f"已下载记录：{len(seen_msgids)} 篇文章，将跳过这些。")

    async with async_playwright() as pw:
        # 使用 ChromeProfileLauncher 启动浏览器上下文
        launcher = ChromeProfileLauncher(
            user_data_dir=r"C:\Users\Administrator\AppData\Local\Temp\DrissionPage\userData\9222",
            chrome_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            headless=False,
        )

        context = await launcher.launch()
        # 应用 playwright-stealth 反检测
        stealth = Stealth()
        await stealth.apply_stealth_async(context)
        page = await context.new_page()

        # 1. 抓取所有文章元信息
        all_articles = await scrape_all_articles(page)
        print(f"共发现 {len(all_articles)} 篇文章，准备下载新文章…")

        # 2. 依次下载，直到达到 limit
        count = 0
        for art in all_articles:
            if count >= limit:
                break
            if art["msgid"] in seen_msgids:
                continue

            print(f"[{count}/{limit}] {art['title']}")
            success = await download_article(context, art, seen_msgids)
            if success:
                count += 1
                await asyncio.sleep(0.5)

    await context.close()
    await launcher.close()              

    print(f"本次共下载 {count} 篇新文章，保存在 {OUTDIR}")

if __name__ == "__main__":
    # 命令行参数解析
    p = argparse.ArgumentParser(description="批量下载微信相册文章（支持下载数量限制与去重）")
    p.add_argument("--limit", type=int, default=20,
                   help="本次最多下载多少篇新文章，默认20") # 不能一次下载太多，可能会触发微信限制，导致图片下载不完整
    args = p.parse_args()

    asyncio.run(main(args.limit))
