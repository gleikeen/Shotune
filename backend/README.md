# Shotune Backend

`Shotune/backend` 是首版 Python 后端，负责两类能力：

- 模板接口：返回和 Android 端一致的模板数据
- 评分接口：接收截图与相机参数，返回分数、标签、建议参数和提示文案

## 运行

在 `backend` 目录下执行：

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 测试

```bash
uv run pytest
```

## 环境变量

- `SHOTUNE_SCORING_MODE`：`auto` / `mock` / `remote`
- `SHOTUNE_MODEL_BASE_URL`
- `SHOTUNE_MODEL_API_KEY`
- `SHOTUNE_MODEL_NAME`
- `SHOTUNE_DATA_DIR`
- `SHOTUNE_REQUEST_TIMEOUT_MS`

默认情况下，若没有配置远程模型环境变量，服务会自动回落到本地 mock 评分，便于联调。

## 接口

- `GET /healthz`
- `GET /templates`
- `GET /templates/{template_id}`
- `POST /score-frame`
