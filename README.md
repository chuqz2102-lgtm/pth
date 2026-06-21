# 光影瞬间 - 图片分享网站

基于 Flask 的个人图片分享网站，深色主题，支持用户注册/登录、图片上传、瀑布流展示、点赞互动。

## 功能特性

- 🔐 用户注册/登录系统
- 📤 拖拽上传图片，自动生成缩略图
- 🖼️ 瀑布流网格展示
- ❤️ AJAX 无刷新点赞
- 🗑️ 图片管理（上传者可删除）
- 📱 响应式设计，支持手机/平板/桌面
- 🎨 现代化深色 UI 主题

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

访问 http://127.0.0.1:5000

## 部署到 Render（免费）

1. Fork 本项目到你的 GitHub
2. 在 [Render.com](https://render.com) 注册账号
3. 点击 "New +" → "Web Service"
4. 连接你的 GitHub 仓库
5. Render 会自动检测 `requirements.txt` 和 `Procfile`
6. 点击 "Create Web Service" 即可

部署后你会获得一个 `xxx.onrender.com` 的域名，全球可访问！

> **注意**：Render 免费计划有 750 小时/月限制，且 `static/uploads/` 中的文件在服务重启后会丢失。
> 如需持久化存储，可改用 Cloudinary 存储图片（见下方）。

## 使用 Cloudinary 云端存储图片（可选）

如果你希望图片永久保存不丢失，可以：
1. 在 [Cloudinary.com](https://cloudinary.com) 注册免费账号（25GB 存储）
2. 在 Render 环境变量中设置 `CLOUDINARY_URL`

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `SECRET_KEY` | Flask 密钥 | 内置默认值 |
| `DATABASE_URL` | 数据库连接（自动） | SQLite |
