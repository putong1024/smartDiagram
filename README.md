# smartDiagram

smartDiagram 是一个基于统一 IR JSON 契约的五模块图表生成系统。

## Modules

- `smartDiagram-server`: Spring Boot 3.2 / Java 17，业务 API、认证、编排和渲染调度
- `smartDiagram-admin`: Vue 3 + Vite + Element Plus 管理后台
- `smartDiagram-app`: 微信小程序用户端，含 4 个 tabBar 页面（首页/模板库/我的图表/我的）和 3 个生成页，接真实接口
- `smartDiagram-web`: Vue 3 + Vite + Element Plus 浏览器端，支持微信登录、模板、生成、导出全流程
- `smartDiagram-draw`: Python 绘图渲染引擎，支持 SVG、PNG、VSDX 三种输出格式

## Principles

- IR JSON 是 `server` 与 `draw` 之间唯一契约
- `admin`、`app`、`web` 统一走后端 API，不直接耦合绘图引擎
- 每个模块独立构建、独立依赖、独立运行
- 跨模块规则优先写入文档，不靠口头约定

## Recommended Reading

1. `doc/绘小智产品需求文档_v1.0.md`
2. `doc/项目架构与开发规范.md`
3. `doc/迭代基线与交付清单.md`

## Startup

### Server

```bash
cd smartDiagram-server
mvn clean package -DskipTests
mvn spring-boot:run
```

### Admin

```bash
cd smartDiagram-admin
npm install
npm run dev
```

### Web

```bash
cd smartDiagram-web
npm install
cp .env.development.example .env.development
npm run dev
```

### Draw

```bash
cd smartDiagram-draw
pip install -r requirements.txt
python main.py --input sample.json --output out.svg --format svg
```

### App

Use WeChat DevTools to open `smartDiagram-app/`.
