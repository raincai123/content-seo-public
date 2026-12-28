# content-seo-public

话题库生成的文章只保存为草稿。可独立调用 [AI 分类与标签](references/taxonomy.md)，按站点词库自动匹配并支持 Excel 手动修正。
面向 B2B 外贸网站的 Codex 内容生产技能。从批量选题到双向内链，支持问答型文章、25 种列表细分类和 18 种表格。适合需要把真实项目经验写进英文文章的工厂、品牌商和编辑团队。

**[阅读完整 30 步 SOP](SOP.md)** · [技能入口](SKILL.md) · [选题分类](references/format.md) · [问答型](references/qa.md) · [列表型](references/listicle.md) · [全站互链](references/internal-links.md)

## 安装

下载并解压仓库，把包含 SKILL.md 的目录命名为 content-seo-public，放到 ~/.codex/skills/ 下。使用 Python 3.10 以上版本。在该目录运行：

```sh
python3 -m pip install -r requirements.txt
```

在新对话中输入以下示例指令。

> $content-seo-public 读取这份话题表，去重、分类并推荐文章类型，先交付 Excel。

> $content-seo-public 对选定话题执行完整 SOP。先查网站旧文，交付 PAA 和 Insight，等我确认后再写问答稿。

> $content-seo-public 扫描指定官网，找出值得双向链接的文章和产品页，仅输出建议。

## 能力范围

语义分类、研究、写作与审核由 AI 执行。Python 脚本处理工作簿、公开静态页面和链接计划。全站抓取需要 curl 和网络。搜索、图片生成、截图与 CMS 写入依赖当前环境提供的工具和权限。没有 CMS 授权时只交付本地文件。定时复测需另行配置。

附带 [SEO/GEO 审核说明](references/audit.md) 和本地统计脚本。报告格式沿用 [DSH SEO/GEO Workbench](https://github.com/gjz18342624299-arch/dsh-seo-geo-workbench) 的 MIT 授权资料，见 [原许可](references/DSH-LICENSE.txt)。不含 DSH Desktop、浏览器扩展或后台同步。

公开仓库只放通用规则和脚本。不要提交客户文件、账号凭据、内部记录或未授权素材。

## AIHubMix 本地设置工具

解压仓库后，在仓库根目录运行 `python3 studio/studio.py`。Mac 也可运行 `bash studio/AIHubMix.command`。建议使用 Python 3.9 或以上版本。浏览器打开 http://127.0.0.1:8367 后，进入「模型与数据」，输入一把 AIHubMix 密钥，获取模型并分别选择内容生产、图片生成和内容复审模型。单次试用会发送提示词并可能产生费用。

密钥仅保留在本地进程内存中。点击断开或在终端按 Ctrl+C 清除。不要提交密钥。此工具独立于 Codex Skill，不改变 Codex 使用的模型。网站、外联和定时任务设置为预览，尚未执行自动同步或发布。
