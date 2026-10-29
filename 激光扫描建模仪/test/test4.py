import requests
from bs4 import BeautifulSoup
import os
import time
from urllib.parse import urljoin, urlparse

def download_single_image(img_url, save_dir, img_index, base_headers):
    """
    单个图片下载核心函数（自动区分普通图片/Bing图片，适配不同下载逻辑）
    :param img_url: 图片完整URL
    :param save_dir: 保存目录
    :param img_index: 图片序号（用于生成文件名）
    :param base_headers: 基础请求头（复用浏览器伪装信息）
    """
    try:
        # --------------------------
        # 1. 区分是否为Bing图片链接
        # --------------------------
        is_bing_image = "tse1-mm.cn.bing.net" in img_url or "tse2-mm.cn.bing.net" in img_url
        if is_bing_image:
            print(f"第{img_index}张是Bing特殊图片，启用重定向处理逻辑")
            # 适配Bing的专用请求头（补充Referer，模拟从Bing主页跳转）
            bing_headers = base_headers.copy()
            bing_headers.update({
                "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
                "Referer": "https://www.bing.com/",  # 关键：避免Bing反爬拦截
                "Connection": "keep-alive"
            })

            # 发送Bing图片请求（必须开启重定向，流式下载）
            img_response = requests.get(
                url=img_url,
                headers=bing_headers,
                timeout=15,
                allow_redirects=True,  # 处理Bing多轮重定向
                stream=True
            )
            img_response.raise_for_status()

            # 验证是否为真实图片（避免下载到HTML反爬页面）
            content_type = img_response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                raise ValueError(f"非图片内容！Content-Type: {content_type}")
            print(f"Bing图片类型验证：{content_type}")

        else:
            # 普通图片逻辑（沿用原请求头，简单下载）
            print(f"第{img_index}张是普通图片，使用常规下载逻辑")
            img_response = requests.get(
                url=img_url,
                headers=base_headers,
                timeout=10,
                allow_redirects=True
            )
            img_response.raise_for_status()

        # --------------------------
        # 2. 统一处理文件名与保存（均保存为JPG）
        # --------------------------
        # 生成文件名（用序号+固定.jpg后缀，避免扩展名错误）
        filename = f"mimg_{img_index}.jpg"
        save_path = os.path.join(save_dir, filename)

        # 分块写入图片（适配大图片，避免内存溢出）
        with open(save_path, "wb") as f:
            for chunk in img_response.iter_content(chunk_size=1024):
                if chunk:  # 过滤空块
                    f.write(chunk)

        print(f"第{img_index}张图片已保存：{save_path}\n")
        time.sleep(1)  # 延迟1秒，避免请求过于频繁

    except Exception as e:
        print(f"第{img_index}张图片下载失败：{str(e)}\n")


def batch_download_mimg_images(target_url, save_dir="mimg_images"):
    """
    批量爬取网页中class为mimg的图片（整合普通图片+Bing图片处理逻辑）
    :param target_url: 目标网页URL（如Bing图片搜索页）
    :param save_dir: 图片保存根目录
    """
    # 1. 初始化准备（创建目录、定义基础请求头）
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        print(f"已创建保存目录：{save_dir}\n")

    # 基础请求头（伪装Chrome浏览器，所有请求复用）
    base_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        # 2. 爬取目标网页，提取所有class为mimg的img标签
        print(f"开始访问目标网页：{target_url}")
        page_response = requests.get(
            url=target_url,
            headers=base_headers,
            timeout=10
        )
        page_response.raise_for_status()  # 若网页请求失败（如404/500），直接报错

        # 解析网页内容
        soup = BeautifulSoup(page_response.text, 'html.parser')
        mimg_tags = soup.find_all('img', class_='mimg')  # 核心：筛选class为mimg的img标签

        # 3. 批量下载图片
        if not mimg_tags:
            print("未找到任何class为'mimg'的img标签，爬取结束")
            return

        print(f"共找到 {len(mimg_tags)} 个目标图片，开始批量下载...\n")
        for index, img_tag in enumerate(mimg_tags, 1):
            # 获取图片src属性（跳过无src的无效标签）
            img_src = img_tag.get('src')
            if not img_src:
                print(f"第{index}张图片无src属性，跳过\n")
                continue

            # 处理相对URL（转为完整URL，避免404）
            full_img_url = urljoin(target_url, img_src)
            print(f"正在处理第{index}张图片：{full_img_url}")

            # 调用单图下载函数（自动适配普通/Bing图片）
            download_single_image(
                img_url=full_img_url,
                save_dir=save_dir,
                img_index=index,
                base_headers=base_headers
            )

        print(f"批量爬取完成！共处理 {len(mimg_tags)} 个图片，保存路径：{os.path.abspath(save_dir)}")

    except Exception as e:
        print(f"网页访问或批量爬取失败：{str(e)}")


if __name__ == "__main__":
    # --------------------------
    # 配置参数（可根据需求修改）
    # --------------------------
    # 目标网页URL（示例：Bing“愤怒的人脸”图片搜索页，含大量class为mimg的图片）
    TARGET_WEBSITE_URL = r"https://cn.bing.com/images/search?q=%E6%84%A4%E6%80%92%E7%9A%84%E4%BA%BA%E8%84%B8&qpvt=%e6%84%a4%e6%80%92%e7%9a%84%e4%ba%ba%e8%84%b8&form=IGRE&first=1&cw=1375&ch=671"
    # 图片保存目录（默认在脚本同级目录下创建“mimg_images”）
    SAVE_DIRECTORY = "mimg_images"

    # 启动批量爬取
    batch_download_mimg_images(
        target_url=TARGET_WEBSITE_URL,
        save_dir=SAVE_DIRECTORY
    )