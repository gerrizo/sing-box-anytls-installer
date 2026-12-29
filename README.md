# sing-box AnyTLS 一键安装脚本

一个基于 Python 的 **sing-box（AnyTLS）一键安装脚本**，适用于 Ubuntu VPS，支持自动安装、TLS 证书生成、随机密码配置、Google BBR 网络优化以及客户端分享链接输出。

---

## 免责声明

本项目仅供 **学习与个人研究用途**。

- 使用者需自行遵守当地法律法规。
- 作者不对任何滥用行为或损失负责。
- 使用者需自行承担使用本脚本所产生的风险。

---

## 🚀 功能特点

- 一键安装最新版 sing-box
- 自动配置 AnyTLS 代理协议
- 自动生成 TLS 自签名证书
- 自动生成随机 AnyTLS 密码
- 自动配置 TLS SNI
- 自动配置 AnyTLS Padding Scheme
- 自动配置 systemd 服务
- 自动设置开机自启动
- 自动开启 Google BBR TCP 拥塞控制算法
- 配合 FQ（Fair Queueing）优化网络数据包调度
- 自动验证 sing-box 配置文件
- 自动生成 AnyTLS 客户端分享链接

---

## 使用前准备

首先需要准备一台可以远程 SSH 连接的 VPS，推荐使用 DigitalOcean。

### 📦 VPS 系统要求

支持系统：

- Ubuntu 24.04 LTS

运行要求：

- Root 权限
- Python 3
- 支持 BBR 的 Linux 内核（BBR 功能需要内核支持）

---

## ⚡ 安装方法

### 一键安装命令

```bash
curl -O https://raw.githubusercontent.com/gerrizo/sing-box-anytls-installer/main/install_anytls.py && sudo python3 install_anytls.py
```

---

也可以手动下载脚本后运行：

```bash
sudo python3 install_anytls.py
```

脚本会自动更新软件包列表并安装所需依赖，无需提前手动安装 OpenSSL 或 curl。

## 📱 客户端连接

安装完成后，脚本将自动生成 AnyTLS 分享链接。

输出内容包括：

- VPS 公网 IP
- AnyTLS 端口（默认 `8443`）
- TLS SNI（默认 `www.bing.com`）
- 随机生成的 AnyTLS 密码
- AnyTLS 客户端分享链接

分享链接示例：

```text
anytls://PASSWORD@YOUR_SERVER_IP:8443?sni=www.bing.com&insecure=1#AnyTLS
```

复制生成的链接，导入支持 AnyTLS 协议的客户端即可使用。

> **注意**：脚本使用自签名 TLS 证书，因此客户端链接包含 `insecure=1`，表示跳过证书验证。连接仍然经过 TLS 加密，但不会验证服务器证书的真实性。

## 🔧 工作原理

脚本主要执行以下步骤：

1. 更新 Ubuntu 软件包列表（`apt-get update`）。
2. 安装必要依赖（`curl`、`OpenSSL`、`CA Certificates`、`kmod`）。
3. 加载 Linux BBR 和 FQ 内核模块。
4. 自动开启 Google BBR + FQ 网络优化。
5. 使用官方安装脚本安装最新版 `sing-box`。
6. 自动生成 TLS 自签名证书及私钥。
7. 自动生成随机 AnyTLS 密码。
8. 写入 `sing-box` 配置文件：`/etc/sing-box/config.json`。
9. 验证 `sing-box` 配置文件。
10. 启用并启动 `sing-box` systemd 服务。
11. 自动获取 VPS 公网 IP。
12. 生成 AnyTLS 客户端分享链接。

## ⚙️ 默认配置

| 配置项目 | 默认值 |
| :--- | :--- |
| 代理协议 | AnyTLS |
| 监听端口 | `8443` |
| TLS SNI | `www.bing.com` |
| 用户名称 | `user1` |
| 密码 | 随机生成 |
| Padding Scheme | 默认自定义配置 |
| TCP 拥塞控制 | BBR |
| Queue Discipline | FQ |
| TLS 证书 | 自签名证书 |

## 🔥 防火墙设置

脚本不会自动修改 VPS 防火墙规则。

如果使用 UFW，需要开放 AnyTLS 端口：

```bash
sudo ufw allow 8443/tcp
```

同时确保 VPS 服务商的云防火墙允许 TCP `8443` 入站连接。

> **提示**：如果使用 Cloudflare DNS，需要将代理服务器对应的 DNS 记录设置为 **DNS Only（灰色云朵）**，因为 Cloudflare 普通代理不支持直接转发 AnyTLS TCP 流量。

## 📄 使用许可

MIT License

## ⭐ 给项目点星

如果你觉得这个项目有帮助，欢迎给项目点一个 Star ⭐。
