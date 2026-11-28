# 慢慢学 · 人工智能训练师四级

适合手机使用的静态学习网站。无需后端、账户或付费 API，题库与讲解随网站一起发布。

## 使用

需要 Node.js 20 或更新版本；无第三方运行依赖，无需 `npm install`。

```sh
npm run dev
```

浏览器打开 http://127.0.0.1:4173 。本地预览只绑定本机；手机访问使用后续部署的公网网址。

- 自由练习：顺序／随机，筛选题型、主题、关键词，即时答案和通俗解析；刷新恢复进度。
- 随机考试：90 分钟、50 判断 + 150 单选、每题 0.5 分；答题卡跳转、自动交卷、成绩回顾。
- 争议题专项：65 道无唯一答案题单独成栏，首页及桌面／手机导航均有入口；支持顺序、随机、逐题跳转和本轮学习进度，不判对错。
- 原卷考试：第 5 部分原始题序与参考答案。
- 错题本、收藏、浏览器本地记录、JSON 备份与导入。
- 题库支持 JSON、CSV 和 Markdown 下载。

## 题库与答案

第 3 部分提取 750 道题（250 判断、500 单选）；第 5 部分 200 道题均与复习题对应，因此去重后仍为 750 道。保留原题干、原选项和原编号。主题是辅助学习分类。

第 3 部分没有答案；200 道原卷覆盖题按第 5 部分参考答案计分，其余为补充知识解答。所有题有针对性讲解。发现参考答案错误或题意不严谨时，通过 `caveat`、`conceptAnswer` 标明实际概念；无唯一解且无原文答案的题 `answer: null`，不计对错，不进入随机考试。不要把补充解答称作官方答案。题库数据审计见 `data/audit.json`。

数据字段：`id`、`part`、`number`、`type`、`text`、`options`、`answer`、`answerSource`、`explanation`、`topic`；可选 `caveat`、`conceptAnswer`、`answerStatus`、`sources`。判断题答案为 T/F，单选为 A/B/C/D。模拟卷全部原始记录在 `data/mock-extracted.json`，映射与题序在 `meta.originalIds`。

修改答案或解析时编辑 `data/*-answers.json`；重新生成并检查：

```sh
python3 scripts/extract.py
python3 scripts/assemble.py
npm run check
npm run build
```

`extract.py` 从留存的原文文本提取题目；若要从 DOCX 重新抽取，可用 `--source-dir` 指定两份文件所在目录。`assemble.py` 严格检查题数、解析、原卷答案一致性，并生成可下载文件。

## GitHub Pages 发布

网站入口：https://mkvoya.github.io/ai-trainer/

当前账号主页已绑定 `tools.dong.mk`，GitHub 会把以上入口重定向到 https://tools.dong.mk/ai-trainer/ 。本项目没有单独绑定域名，也没有修改账号主页的现有设置。

仓库：https://github.com/mkvoya/ai-trainer

`trunk` 分支保存项目源码；`gh-pages` 分支仅保存构建后的静态文件，GitHub Pages 从该分支根目录发布。不使用自定义域名，无需 DNS 设置。

本地修改后执行：

```sh
npm run check
npm run build
```

将 `dist/` 内的全部文件（包括 `.nojekyll`）更新到 `gh-pages` 分支根目录并推送，GitHub Pages 会自动发布。只推送源码分支不会更新线上网站。

页面采用相对资源路径和 hash 路由，支持 `/ai-trainer/` 仓库子路径，无需服务器重写规则。所有字体、图标和代码均为本地资源，运行时无需第三方 CDN。

## 记录与限制

学习记录存于 `localStorage`，不会跨设备或浏览器自动同步；换设备时导出并导入记录。导入只替换练习统计与收藏，当前试卷、当前练习不受影响。最近保留 15 次试卷；备份包含历史试卷，但界面不导入历史试卷。

浏览器关闭后无后台执行；再次打开时用绝对截止时间检查到期，并立即自动交卷。时间基于设备时钟，不适用于防作弊的正式考试。清理站点数据、无痕模式或浏览器禁用存储可能导致记录丢失；界面会在保存失败时提醒备份。

原文未注明合格线，因此网站只报告分数，不认定通过／不通过。考试未答题计 0 分；错题本只记录实际作答错误的题，未答题可在试卷回顾中查看。

## 检查

`npm run check` 检查 JavaScript 语法及数据／核心逻辑，覆盖题量与原卷答案对应、抽题配比与去重、评分、截止时间、过滤、导入数据。浏览器界面需检查手机排版、作答反馈、恢复进度和交卷。
