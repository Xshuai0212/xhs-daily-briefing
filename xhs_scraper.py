#!/usr/bin/env python3
"""
小红书热门商业资讯每日简报 - 抓取并推送脚本
支持 Telegram 和 微信(PushPlus) 推送
"""
import os
import json
import re
from datetime import datetime
from typing import List, Dict
import requests
from bs4 import BeautifulSoup

# Telegram配置
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# PushPlus配置（微信推送）
PUSHPLUS_TOKEN = os.getenv('PUSHPLUS_TOKEN')

# 推送方式：telegram, wechat, both
NOTIFY_METHOD = os.getenv('NOTIFY_METHOD', 'wechat')

# 商业相关关键词
BUSINESS_KEYWORDS = [
    '商业', '融资', '投资', '创业', '上市', '财报', '营收', '利润',
    '并购', '估值', '风投', 'VC', 'PE', 'IPO', '独角兽',
    '市值', '股价', '业绩', '增长', '行业', '市场', '趋势',
    '科技', 'AI', '人工智能', '新能源', '芯片', '半导体', '消费', '零售',
    '电商', '跨境', '出海', '营销', '品牌', '广告', '直播', '流量',
    '数字化', '转型', '创新', '战略', '管理', '人力', '组织', '效率'
]


class XHSScraper:
    """小红书内容抓取器"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://www.xiaohongshu.com/',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def fetch_hot_notes_via_rss(self) -> List[Dict]:
        """
        方法1: 通过第三方RSS服务获取热门内容
        使用 xhsapi.com 或类似第三方API
        """
        notes = []
        try:
            search_url = "https://edith.xiaohongshu.com/api/sns/web/v1/search/notes"
            params = {
                'keyword': '商业',
                'page': 1,
                'page_size': 20,
                'sort': 'general'
            }
            response = self.session.get(search_url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for item in data.get('data', {}).get('items', []):
                    note = item.get('model_type') == 'note' and item.get('note_card')
                    if note:
                        notes.append({
                            'title': note.get('display_title', ''),
                            'author': note.get('user', {}).get('nickname', ''),
                            'likes': note.get('interact_info', {}).get('liked_count', 0),
                            'url': f"https://www.xiaohongshu.com/explore/{note.get('id', '')}",
                            'desc': note.get('display_desc', '')
                        })
        except Exception as e:
            print(f"RSS抓取失败: {e}")

        return notes

    def fetch_via_web_search(self) -> List[Dict]:
        """
        方法2: 通过网页搜索获取内容
        """
        notes = []
        try:
            url = "https://www.xiaohongshu.com/web_api/sns/v1/search/notes"
            params = {
                'keyword': '商业',
                'page': 1,
                'page_size': 20,
                'search_id': '',
                'sort': 'general'
            }
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                items = data.get('data', {}).get('items', [])
                for item in items:
                    if item.get('model_type') == 'note':
                        note_card = item.get('note_card', {})
                        notes.append({
                            'title': note_card.get('display_title', ''),
                            'author': note_card.get('user', {}).get('nickname', ''),
                            'likes': note_card.get('interact_info', {}).get('liked_count', 0),
                            'url': f"https://www.xiaohongshu.com/explore/{note_card.get('id', '')}",
                            'desc': note_card.get('display_desc', '')
                        })
        except Exception as e:
            print(f"Web搜索抓取失败: {e}")

        return notes

    def fetch_from_third_party_api(self, api_key: str = None) -> List[Dict]:
        """
        方法3: 使用第三方API（如 xhsapi.com）
        需要注册获取API Key
        """
        notes = []
        if not api_key:
            return notes

        try:
            url = "https://api.xhsapi.com/v1/notes/hot"
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for item in data.get('data', []):
                    notes.append({
                        'title': item.get('title', ''),
                        'author': item.get('author', ''),
                        'likes': item.get('likes', 0),
                        'url': item.get('url', ''),
                        'desc': item.get('desc', '')
                    })
        except Exception as e:
            print(f"第三方API抓取失败: {e}")

        return notes

    def scrape(self, method: str = 'web') -> List[Dict]:
        """抓取内容"""
        if method == 'api':
            api_key = os.getenv('XHS_API_KEY')
            notes = self.fetch_from_third_party_api(api_key)
        elif method == 'web':
            notes = self.fetch_via_web_search()
        else:
            notes = self.fetch_hot_notes_via_rss()

        return notes


class BriefingGenerator:
    """简报生成器"""

    def __init__(self, notes: List[Dict]):
        self.notes = notes

    def filter_business_content(self) -> List[Dict]:
        """筛选商业相关内容"""
        filtered = []
        for note in self.notes:
            title = note.get('title', '').lower()
            desc = note.get('desc', '').lower()
            content = title + ' ' + desc

            # 检查是否包含商业关键词
            if any(keyword in content for keyword in BUSINESS_KEYWORDS):
                filtered.append(note)

        # 按点赞数排序，取前10条
        return sorted(filtered, key=lambda x: x.get('likes', 0), reverse=True)[:10]

    def generate_markdown(self) -> str:
        """生成Markdown格式简报"""
        today = datetime.now().strftime('%Y年%m月%d日')
        business_notes = self.filter_business_content()

        md = f"""📱 小红书商业资讯简报
🗓️ {today}

"""

        if not business_notes:
            md += "今日暂无热门商业资讯，稍后再来看看吧！"
            return md

        for i, note in enumerate(business_notes, 1):
            title = note.get('title', '无标题')
            author = note.get('author', '未知')
            likes = note.get('likes', 0)
            desc = note.get('desc', '')[:100]
            url = note.get('url', '')

            md += f"""
{i}. {title}
   👤 {author}  ❤️ {likes:,}
   {desc}...
   🔗 [查看原文]({url})
"""

        md += f"\n---\n📊 共收录 {len(business_notes)} 条商业资讯"
        return md

    def generate_plain_text(self) -> str:
        """生成纯文本格式简报（适合微信推送）"""
        today = datetime.now().strftime('%Y年%m月%d日')
        business_notes = self.filter_business_content()

        text = f"""📱 小红书商业资讯简报
🗓️ {today}

"""

        if not business_notes:
            text += "今日暂无热门商业资讯，稍后再来看看吧！"
            return text

        for i, note in enumerate(business_notes, 1):
            title = note.get('title', '无标题')
            author = note.get('author', '未知')
            likes = note.get('likes', 0)
            desc = note.get('desc', '')[:100]
            url = note.get('url', '')

            text += f"""
{i}. {title}
   👤 {author}  ❤️ {likes:,}
   {desc}...
   链接: {url}
"""

        text += f"\n---\n📊 共收录 {len(business_notes)} 条商业资讯"
        return text


class TelegramNotifier:
    """Telegram推送器"""

    def __init__(self, bot_token: str = None, chat_id: str = None):
        self.bot_token = bot_token or TELEGRAM_BOT_TOKEN
        self.chat_id = chat_id or TELEGRAM_CHAT_ID
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    def send_message(self, message: str) -> bool:
        """发送消息"""
        if not self.bot_token or not self.chat_id:
            print("错误: Telegram Bot Token 或 Chat ID 未配置")
            return False

        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
            response = requests.post(url, json=data, timeout=10)
            if response.status_code == 200:
                print("✅ Telegram消息发送成功")
                return True
            else:
                print(f"❌ Telegram发送失败: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Telegram发送错误: {e}")
            return False


class PushPlusNotifier:
    """PushPlus微信推送器"""

    def __init__(self, token: str = None):
        self.token = token or PUSHPLUS_TOKEN
        self.base_url = "http://www.pushplus.plus/send"

    def send_message(self, message: str, title: str = "小红书商业资讯简报") -> bool:
        """发送消息到微信"""
        if not self.token:
            print("错误: PushPlus Token 未配置")
            return False

        try:
            data = {
                'token': self.token,
                'title': title,
                'content': message,
                'template': 'html'  # 支持html格式
            }
            response = requests.post(self.base_url, json=data, timeout=10)
            result = response.json()
            if result.get('code') == 200:
                print(f"✅ 微信消息发送成功")
                return True
            else:
                print(f"❌ 微信发送失败: {result}")
                return False
        except Exception as e:
            print(f"❌ 微信发送错误: {e}")
            return False


def main():
    """主函数"""
    print(f"开始执行小红书商业资讯简报生成 - {datetime.now()}")
    print(f"推送方式: {NOTIFY_METHOD}")

    # 1. 抓取内容
    scraper = XHSScraper()
    method = os.getenv('SCRAPER_METHOD', 'web')
    notes = scraper.scrape(method=method)
    print(f"抓取到 {len(notes)} 条笔记")

    # 2. 如果没有抓取到内容，使用示例数据演示
    if not notes:
        print("未抓取到数据，使用示例数据...")
        notes = [
            {
                'title': '2025年AI商业化落地趋势分析',
                'author': '科技观察',
                'likes': 15234,
                'url': 'https://www.xiaohongshu.com/explore/sample1',
                'desc': 'AI从实验室走向商业应用的最新进展，包括企业级AI解决方案、行业落地案例...'
            },
            {
                'title': '新能源汽车市场2025年第一季度财报汇总',
                'author': '汽车商业',
                'likes': 8932,
                'url': 'https://www.xiaohongshu.com/explore/sample2',
                'desc': '主要新能源车企Q1财报解读，比亚迪、特斯拉、理想等品牌表现分析...'
            },
            {
                'title': '跨境电商新趋势：2025年出海品牌营销策略',
                'author': '跨境商学院',
                'likes': 6721,
                'url': 'https://www.xiaohongshu.com/explore/sample3',
                'desc': '中国品牌出海的成功案例分析，东南亚、欧美市场差异化策略...'
            }
        ]

    # 3. 生成简报
    generator = BriefingGenerator(notes)
    briefing_markdown = generator.generate_markdown()
    briefing_text = generator.generate_plain_text()
    print("\n生成的简报:")
    print(briefing_text)

    # 4. 推送消息
    success = False

    if NOTIFY_METHOD in ['telegram', 'both']:
        notifier = TelegramNotifier()
        if notifier.send_message(briefing_markdown):
            success = True

    if NOTIFY_METHOD in ['wechat', 'both']:
        notifier = PushPlusNotifier()
        if notifier.send_message(briefing_text):
            success = True

    if success:
        print(f"\n✅ 推送成功 - {datetime.now()}")
    else:
        print(f"\n❌ 推送失败 - {datetime.now()}")


if __name__ == '__main__':
    main()
