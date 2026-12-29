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

