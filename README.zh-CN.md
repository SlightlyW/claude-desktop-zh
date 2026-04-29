# claude-desktop-zh

Claude Desktop macOS 简体中文汉化补丁项目。

> 本仓库**不包含** Claude 官方二进制，也**不分发**修改后的 `.app`。它只提供补丁脚本、翻译资源和文档，用于对你本机已经安装的 Claude Desktop 做汉化。

## 当前状态

- 当前验证版本：**Claude Desktop 1.5354.0**
- 版本提示：不同 Claude Desktop 版本不一定能使用这个补丁，后续版本不保证兼容。
- 支持一键安装
- 支持回滚
- 支持自动 patch locale whitelist
- 支持自动 patch 侧边栏硬编码文案
- 支持同步重建 `.zst` 压缩资源
- 当前覆盖率统计：Desktop **97.51%** (`352/361`)，Frontend **90.25%** (`11937/13227`)，Statsig **100%** (`46/46`)

## 快速开始

### 1. 克隆仓库

```bash
git clone <your-repo-url>
cd claude-desktop-zh
```

### 2. 一键安装

```bash
bash scripts/install.sh
```

如果你的 Claude 不在默认路径：

```bash
bash scripts/install.sh "/path/to/Claude.app"
```

### 3. 手动执行补丁

```bash
python3 scripts/patch_claude_mac_zh_cn.py --app "/Applications/Claude.app"
```

### 4. 检查是否已正确打补丁

```bash
python3 scripts/patch_claude_mac_zh_cn.py --app "/Applications/Claude.app" --verify
```

## 回滚

补丁成功后会输出备份目录和回滚命令。

示例：

```bash
python3 scripts/rollback_claude_mac_zh_cn.py --app "/Applications/Claude.app" --backup-dir "./backups/Claude.app-backup-YYYYMMDD-HHMMSS"
```

## 依赖要求

- macOS
- 已安装 Claude Desktop
- Python 3
- 系统中可用 `zstd`

## 风险说明

- 直接修改 `Claude.app` 内部文件可能导致应用签名失效。
- Claude 更新后可能覆盖补丁。
- 后续版本可能修改资源文件名或内部结构，导致脚本需要适配。
- 本仓库目前只验证过 `1.5354.0`。

## 仓库结构

```text
scripts/    安装、补丁、构建、回滚脚本
resources/  zh-CN 资源和维护输入资源
examples/   示例配置
docs/       验证和开发文档
```

## 给维护者

重新生成 merged zh-CN 资源：

```bash
python3 scripts/build_zh_resources.py --app "/Applications/Claude.app"
```

更多说明：
- `docs/verification.md`
- `docs/development.md`
