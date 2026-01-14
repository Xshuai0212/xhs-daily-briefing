# 小红书每日商业简报

每天早上8点自动抓取小红书热门商业资讯，生成简报并推送到你的 Telegram。

## 功能特性

- 自动抓取小红书热门内容
- 智能筛选商业相关资讯
- 生成格式化的简报
- 定时推送到 Telegram
- 基于 GitHub Actions 免费运行

## 配置步骤

### 1. 创建 Telegram Bot

1. 在 Telegram 中搜索 [@BotFather](https://t.me/botfather)
2. 发送 `/newbot` 创建新机器人，按提示设置名称
3. 获取 `Bot Token`，格式如：`123456789:ABCdefGHIjklMNOpqrsTUVwxyz`

### 2. 获取 Chat ID

1. 在 Telegram 中搜索 [@userinfobot](https://t.me/userinfobot)
2. 发送任意消息，获取你的 `Chat ID`

### 3. 创建 GitHub 仓库并配置 Secrets

```bash
# 初始化git仓库
cd /Users/xs/xhs-daily-briefing
git init
git add .
git commit -m "Initial commit"

# 创建GitHub仓库后，关联并推送
git remote add origin https://github.com/YOUR_USERNAME/xhs-daily-briefing.git
git branch -M main
git push -u origin main
```

在 GitHub 仓库设置中添加以下 Secrets：

| Secret名称 | 值 | 必需 |
|-----------|---|------|
| `TELEGRAM_BOT_TOKEN` | 你的Bot Token | 是 |
| `TELEGRAM_CHAT_ID` | 你的Chat ID | 是 |
| `XHS_API_KEY` | 第三方API Key（可选） | 否 |

### 4. 启用 GitHub Actions

推送代码后，进入仓库：
1. 点击 **Actions** 标签页
2. 点击 **I understand my workflows, go ahead and enable them**
3. 定时任务会在每天早上8点（北京时间）自动运行

### 5. 手动测试

在 Actions 页面选择 **小红书每日商业简报** workflow，点击 **Run workflow** 手动触发。

## 项目结构

```
xhs-daily-briefing/
├── .github/
│   └── workflows/
│       └── daily-briefing.yml    # GitHub Actions配置
├── xhs_scraper.py                # 主脚本
├── requirements.txt              # Python依赖
└── README.md                     # 说明文档
```

## 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 设置环境变量
export TELEGRAM_BOT_TOKEN="your_bot_token"
export TELEGRAM_CHAT_ID="your_chat_id"

# 运行脚本
python xhs_scraper.py
```

## 注意事项

1. 小红书有反爬机制，直接爬取可能不稳定
2. 如果需要更稳定的数据源，可以考虑：
   - 使用第三方API（如 xhsapi.com）
   - 使用 Playwright/Selenium 模拟浏览器
3. GitHub Actions 免费版有运行时长限制（每月2000分钟）

## 简报样式

```
📱 小红书商业资讯简报
🗓️ 2025年01月14日

1. 2025年AI商业化落地趋势分析
   👤 科技观察  ❤️ 15,234
   AI从实验室走向商业应用的最新进展...
   🔗 [查看原文](https://www.xiaohongshu.com/explore/xxx)

2. 新能源汽车市场2025年第一季度财报汇总
   👤 汽车商业  ❤️ 8,932
   主要新能源车企Q1财报解读...
   🔗 [查看原文](https://www.xiaohongshu.com/explore/xxx)

...
```

## 常见问题

**Q: 为什么收不到推送？**
A: 检查以下内容：
1. Telegram Bot Token 和 Chat ID 是否正确
2. GitHub Actions 是否已启用
3. 查看 Actions 运行日志确认是否有错误

**Q: 如何修改推送时间？**
A: 编辑 `.github/workflows/daily-briefing.yml` 中的 `cron` 表达式。UTC时间=北京时间-8小时。

**Q: 数据抓取失败怎么办？**
A: 脚本会自动使用示例数据，你可以考虑使用第三方API或更新抓取逻辑。

## License

MIT
