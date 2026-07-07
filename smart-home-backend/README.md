# 智能家居后端与数据库

这是 1 号同学负责的后端模块，提供数据库、API、演示数据和软硬件对接入口。

## 已完成功能

- 授权人员管理数据
- 当前设备状态数据
- 温度、灯光、门窗历史数据
- 摄像头拍照记录
- YOLO/人脸识别结果记录
- 门禁日志记录
- 前端 GUI 所需 API
- 硬件上传数据接口
- 远程控制设备接口

## 运行方式

进入后端目录：

```bash
cd smart-home-backend
python3 app.py
```

启动后访问：

```text
http://127.0.0.1:8000/api/health
```

数据库会自动创建在：

```text
smart-home-backend/data/smart_home.db
```

摄像头演示照片记录会保存在：

```text
smart-home-backend/data/snapshots/
```

## 前端连接方式

现有 Vue 前端默认使用模拟数据。要连接真实后端，启动前端时设置：

```bash
cd smart-home-gui
VITE_USE_MOCK=false VITE_API_BASE_URL=http://127.0.0.1:8000/api pnpm dev
```

## 数据库表

### authorized_people

授权人员信息。

| 字段 | 说明 |
| --- | --- |
| id | 人员编号 |
| name | 姓名 |
| role | 身份 |
| access_level | 授权/拒绝 |
| face_image_path | 人脸图片路径 |
| last_access_at | 最近访问时间 |
| created_at | 创建时间 |

### device_status

当前设备状态。

| 字段 | 说明 |
| --- | --- |
| device_name | 设备名 |
| status | 状态 |
| numeric_value | 数值，例如亮度、温度、开关 0/1 |
| updated_at | 更新时间 |

### sensor_history

历史传感器数据。

| 字段 | 说明 |
| --- | --- |
| temperature | 温度 |
| brightness | 灯光亮度 |
| door_open | 门是否打开 |
| window_open | 窗是否打开 |
| balcony_open | 阳台门是否打开 |
| fan_on | 风扇是否开启 |
| ac_on | 空调是否开启 |
| recorded_at | 记录时间 |

### camera_snapshots

摄像头照片记录。

### recognition_results

YOLO 和人脸识别结果。

### access_logs

门禁访问日志。

## 主要接口

### 健康检查

```http
GET /api/health
```

### 获取首页状态

```http
GET /api/dashboard
```

返回温度、门禁、灯光、风扇、空调、门窗、摄像头识别结果。

### 获取授权人员

```http
GET /api/authorized-people
```

### 查询历史数据

```http
GET /api/history?hours=12
```

### 控制灯光

```http
PATCH /api/devices/light
Content-Type: application/json

{
  "lightOn": true,
  "brightness": 80
}
```

### 控制风扇

```http
PATCH /api/devices/fan
Content-Type: application/json

{
  "fanOn": true
}
```

### 控制空调

```http
PATCH /api/devices/ac
Content-Type: application/json

{
  "acOn": true
}
```

### 控制门禁

```http
PATCH /api/devices/door
Content-Type: application/json

{
  "doorOpen": true
}
```

### 控制窗户

```http
PATCH /api/devices/window
Content-Type: application/json

{
  "windowOpen": false
}
```

### 摄像头拍照

```http
POST /api/camera/snapshot
```

当前版本会创建一条演示照片记录，并返回模拟 YOLO 识别结果。

### 人脸识别

```http
POST /api/access/face-recognition
Content-Type: application/json

{
  "name": "李同学"
}
```

演示数据中：

- 李同学：授权
- 王同学：授权
- 陌生人：拒绝

### 硬件上传传感器数据

```http
POST /api/hardware/telemetry
Content-Type: application/json

{
  "temperature": 31.2,
  "doorOpen": false,
  "windowOpen": true,
  "brightness": 65,
  "fanOn": false,
  "acOn": false
}
```

如果上传温度超过阈值，后端会自动把风扇状态改为开启。

## 给其他同学的对接说明

### 给 2 号 AI 同学

AI 模块最终需要把结果传给后端。当前先用后端内置模拟结果，后续可以替换为真实识别。

人脸识别建议输出：

```json
{
  "name": "李同学",
  "allowed": true,
  "confidence": 0.92
}
```

YOLO 建议输出：

```json
{
  "detections": [
    { "label": "person", "confidence": 0.94 },
    { "label": "lamp", "confidence": 0.87 }
  ]
}
```

### 给 3 号前端同学

前端需要调用的接口已经准备好。现有页面使用的路径基本都能直接对上。

### 给 4 号硬件通信同学

硬件可以先用 `/api/hardware/telemetry` 上传状态。控制命令由 `/api/devices/...` 接收，后续如果需要串口、MQTT 或 ESP32 HTTP 回调，可以在这个后端基础上继续扩展。
