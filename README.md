# WorkBuddy 每日自动签到（GitHub Actions 云端版）

每天北京时间 09:00 自动签到领积分，**电脑关机也照常运行**。接口直签，无需 GUI、无需本机常驻。

代码基于 MIT 开源项目 [`tslshuli/workbuddy-checkin-public`](https://github.com/tslshuli/workbuddy-checkin-public)，令牌获取工具来自 [`L0NE-6/WorkBuddy-Daily`](https://github.com/L0NE-6/WorkBuddy-Daily)，已保留原 LICENSE 署名。

> 风险提示：本项目走的是逆向私有接口，非官方能力，仅供个人自动化使用，请遵守 WorkBuddy 服务条款，风险自负。只签到（本项目）比全领成长任务的账号风控风险低。

---

## 一、这套代码做了什么

- 云端定时（`cron: 0 1 * * *` UTC = 北京时间 09:00）调用签到接口，每天领约 100 积分。
- 当日已签到时幂等跳过（`code=10001`），不重复领取。
- 凭据只存 GitHub Secrets，代码里没有任何 token；运行日志做了白名单脱敏。
- 可选失败提醒（企业微信 / PushPlus / Server酱 / Bark）。

---

## 二、配置步骤（只需做一次）

### 第 1 步：拿到长效令牌（refreshToken）

客户端 5.6.2+ 的登录态是加密的，无法直接读取。用短信验证码登录工具拿明文令牌：

```bash
# 本机需装 requests： pip install requests
python workbuddy_login.py --verify
# 按提示输入手机号 + 收到的验证码
```

成功后会输出 `手机号:AT:RT` 三段。**取第三段的 RT**（refreshToken），准备填入 Secret。

> 若你的客户端是很老的版本（5.5.x 及更早，登录态未加密），也可试 `python scripts/copy_token_to_clipboard.py` 直接复制长效令牌。

### 第 2 步：添加 GitHub Secrets

仓库 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**，添加：

| Secret 名 | 值 | 必填 |
|---|---|---|
| `WB_REFRESH_TOKEN` | 第 1 步拿到的 **RT**（refreshToken，明文） | ✅ 必填 |
| `WB_DOMAIN` | `www.codebuddy.cn`（国内版默认，可不填） | 可选 |

通知通道（可选，不填就不推送）：`WECOM_WEBHOOK` / `PUSHPLUS_TOKEN` / `SERVERCHAN_SENDKEY` / `BARK_URL`，成功也播报再加 `SUCCESS_NOTIFY=true`。

### 第 3 步：手动验证

仓库 → **Actions** → 左侧选 **WorkBuddy 每日自动签到** → **Run workflow**。

首次建议先勾选「仅查询状态」跑一次，确认接口联通，再跑一次真实签到。看到摘要里 `结果为成功`、`动作为签到成功` 即配置成功。

之后每天 09:00 自动执行，无需再管电脑。

---

## 三、续期

`WB_REFRESH_TOKEN` 约 60 天有效。失败时（会收到通知或 Actions 红灯）重新执行一次：

```bash
python workbuddy_login.py --verify
```

把新的 RT 覆盖更新到 Secret `WB_REFRESH_TOKEN` 即可。

---

## 四、文件说明

| 文件 | 作用 |
|---|---|
| `.github/workflows/checkin.yml` | 云端定时工作流（每天 09:00 北京时间） |
| `scripts/workbuddy_checkin.py` | 签到主脚本（零依赖，接口直签） |
| `scripts/sync_token_to_github.py` | 本机登录态 → GitHub Secrets 同步（配了 gh 可一键写入） |
| `scripts/copy_token_to_clipboard.py` | 复制令牌到剪贴板（手动配置 Secrets 用） |
| `scripts/gen_notify_config.py` | CI 环境生成推送配置 |
| `scripts/summarize_result.py` | 生成脱敏的 Actions 运行摘要 |
| `workbuddy_login.py` | 短信验证码登录工具（5.6.2+ 加密登录态取明文令牌用） |

---

## 五、安全

- 所有凭据只在你的 GitHub Secrets 里，绝不进代码、不进日志。
- `wb_login_result.json` 含明文令牌，已在 `.gitignore` 中排除，**切勿提交**。
- 凭据一旦疑似泄露：立即在手机/客户端退出并重新登录使旧令牌失效，再更新 Secret。
