# Shotune Android 智能拍照 App 实施方案

## 1. 目标

打造一个 `Android 10+` 原生拍照 App，优先兼容 `小米 / 红米`，围绕前摄自拍场景建立实时拍摄闭环：

1. 每秒采样当前相机参数和预览截图。
2. 根据本地姿态识别和云端美学评分自动微调相机参数。
3. 当评分达到阈值时，提示用户手动拍摄。
4. 支持模板化构图、姿势引导、语音提示和会话记录。

## 2. 已锁定决策

- 平台：`Android 原生`
- 最低系统：`Android 10+`
- UI：`Jetpack Compose`
- 架构：`MVVM + StateFlow + Coroutines`
- 相机栈：`CameraX + Camera2 Interop`
- 审美评分：`云端大模型`
- 姿势引导：`本地人体关键点 + 语音提示 + 取景框`
- 主镜头：`前摄自拍优先`
- 拍摄触发：`评分达标后提示用户手动拍`
- 模板范围：`自拍 / 半身 / 全身 / 双人`
- 评分返回：`总分 + 标签 + 参数建议`
- 数据策略：`仅本地保存最近 10 次会话`
- 语音风格：`短句指令式`
- 首版后端：`最小评分接口`

## 3. 总体架构

### 3.1 客户端模块

- `app`：应用入口、导航、权限
- `camera`：相机预览、拍照、参数控制、机型能力探测
- `analysis`：预览帧采样、轻量图像质量判断、上传载荷生成
- `pose`：人体关键点检测、构图偏差计算、姿势提示
- `scoring`：云端评分请求、超时控制、结果缓存、降级逻辑
- `tuning`：自动调参状态机
- `template`：模板配置、构图规则、默认参数策略
- `session`：会话保存、最近 10 次记录淘汰、历史查看
- `tts`：语音提示节流与播报

### 3.2 核心闭环

1. 打开相机预览。
2. 每秒从预览流抽一帧。
3. 本地做亮度、模糊、主体存在、姿态稳定性检测。
4. 有效帧送入云端评分接口。
5. 根据评分结果和最近趋势决定是否微调参数。
6. 叠加构图框并播报姿势指令。
7. 达到阈值后进入 `Ready` 状态，提示用户手动拍照。
8. 保存原图、最终参数、评分轨迹和提示轨迹。

## 4. 详细实施步骤

## Step 1. 搭建工程骨架

### 行动路径

1. 初始化 Android 工程，先用单 `app` 模块起步。
2. 接入依赖：`Compose`、`CameraX`、`Camera2`、`Retrofit`、`OkHttp`、`Room`、`WorkManager`、`MediaPipe Pose`。
3. 创建两页主界面：模板页、拍摄页。
4. 建立基础包结构：`camera / analysis / pose / scoring / tuning / template / session / ui / data`。
5. 创建统一依赖注入入口，首版可先用手写 `AppContainer`，后续再切 `Hilt`。

### 代码实现注意事项

- 相机、分析、网络不要跑在主线程。
- Compose 只消费 `UiState`，不要在 Composable 内直接持有 CameraX 控制对象。
- Activity 恢复后要能重新绑定 Preview、Analysis、Capture 三条 use case。

## Step 2. 完成权限流和前摄优先相机底座

### 行动路径

1. 接入相机权限、录音权限。
2. 默认进入前摄预览。
3. 封装 `ShotuneCameraController`，统一管理：
   - `Preview`
   - `ImageAnalysis`
   - `ImageCapture`
   - 镜头切换
   - 参数读写
4. 增加前后台切换恢复逻辑。
5. 保留后摄入口，但首版交互以前摄为主。

### 代码实现注意事项

- 小米/红米机型在权限弹窗回来后更容易出现绑定失败，控制器要支持重建。
- `ImageAnalysis` 使用 `KEEP_ONLY_LATEST` 背压策略。
- 前摄镜像和关键点坐标映射必须统一，不然引导框会左右反转。

## Step 3. 做机型能力探测和参数安全层

### 行动路径

1. 通过 `Camera2CameraInfo` 读取 `CameraCharacteristics`。
2. 建立 `DeviceCapability` 模型，至少包含：
   - 曝光补偿范围
   - 支持的 AF / AE / AWB 模式
   - 是否支持变焦
   - 闪光灯能力
   - 支持输出尺寸
3. 做品牌和型号识别，记录小米/红米兼容性差异。
4. 建立参数写入前的裁剪层，只允许写入设备支持的值。
5. 为失败参数写入加回退逻辑。

### 代码实现注意事项

- 首版不要依赖手动 ISO / 快门，这些兼容性差。
- 优先用曝光补偿、AWB 模式、AF 模式、变焦完成自动调参。
- 参数设置失败不能把状态机拖死，必须可降级继续预览。

## Step 4. 建立每秒采样的分析链路

### 行动路径

1. 在 `ImageAnalysis` 中每秒抽样一帧。
2. 生成 `ScoringTick`，包含：
   - 时间戳
   - 模板 ID
   - 当前相机参数
   - 设备信息
   - 压缩后的预览图
3. 本地做门控判断：
   - 过暗
   - 过曝
   - 模糊
   - 无主人体
   - 连续重复帧
4. 无效帧直接跳过评分请求。
5. 把有效帧和本地分析结果传给姿态模块与评分模块。

### 代码实现注意事项

- `ImageProxy` 必须及时关闭。
- 缩略图分辨率建议控制在 `360p` 左右。
- 避免每秒分配大量 bitmap，尽量复用 buffer。
- 分析链路要有节流，不要因网络等待堆积帧。

## Step 5. 实现本地姿态识别和取景框引导

### 行动路径

1. 接入本地人体关键点检测。
2. 计算主体中心、占比、肩线角度、头部姿态、与模板框偏差。
3. 在预览层叠加黑框或白框。
4. 生成短句指令式提示，如：
   - `左移一点`
   - `后退半步`
   - `抬头一点`
   - `保持不动`
5. 将姿态判断结果传给调参状态机和评分请求。

### 代码实现注意事项

- 多人场景要固定主人体选择规则，建议默认选居中且面积最大的主体。
- 姿态不稳定时不要高频切换提示。
- 取景框坐标要和前摄镜像后的预览画面保持一致。

## Step 6. 建立模板系统

### 行动路径

1. 用本地 JSON 定义模板配置。
2. 每个模板包含：
   - `templateId`
   - 名称
   - 适用人数
   - 目标构图框
   - 关键点约束
   - 默认参数策略
   - 评分阈值
   - 提示词
3. 首版实现 4 个模板：
   - 自拍
   - 半身
   - 全身
   - 双人
4. 进入拍摄页时根据模板初始化默认参数策略和引导框。
5. 模板切换时重置评分上下文和调参状态机。

### 代码实现注意事项

- 模板必须数据驱动，不要把规则写死在 `ViewModel`。
- 关键点约束不要一开始做得过细，先定义可稳定实现的规则。
- 双人模板要单独处理人物中心和左右平衡判断。

## Step 7. 接入云端评分接口

### 行动路径

1. 定义 `POST /score-frame` 接口。
2. 请求体包含：
   - `templateId`
   - `deviceInfo`
   - `frameImage`
   - `cameraParams`
   - `poseSummary`
   - `historyContext`
3. 响应体包含：
   - `score`
   - `reasonTags`
   - `suggestedParams`
   - `thresholdReached`
   - `guidanceText`
4. 客户端做超时控制、请求去重、响应校验。
5. 网络失败时继续保留本地姿态引导，允许用户手动拍照。

### 代码实现注意事项

- 每次只允许一个评分请求在飞行中。
- 单次超时建议控制在 `600-800ms`。
- `suggestedParams` 必须允许部分返回，不能要求服务端每次给全量参数。
- 客户端要对云端建议做二次裁剪，不能直接下发到底层相机。

## Step 8. 实现自动调参状态机

### 行动路径

1. 定义状态：
   - `Idle`
   - `Scanning`
   - `Tuning`
   - `Ready`
   - `Captured`
   - `Degraded`
2. 根据最近几次评分走势决定是否调参。
3. 优先调整：
   - 曝光补偿
   - AF / AWB 模式
   - 轻微变焦
4. 达到模板阈值时进入 `Ready`，提示用户手动拍。
5. 连续多次无提升时进入 `Degraded`，提示先调整姿势或环境。

### 代码实现注意事项

- 一次只调整 1 到 2 个参数，避免多变量同时变化。
- 每个参数都要有冷却窗口，防止来回振荡。
- 分数高但姿态不合格时不能进入 `Ready`。
- 需要记录“哪次参数变动带来了提升”，便于后续优化策略。

## Step 9. 完成拍照保存和会话管理

### 行动路径

1. 达到 `Ready` 后提示用户手动拍照。
2. 拍照成功后保存：
   - 原图
   - 最终参数
   - 最近评分轨迹
   - 姿态提示轨迹
   - 模板和设备信息
3. 元数据使用 `Room` 保存，图片保存在应用私有目录。
4. 实现“仅保留最近 10 次会话”的淘汰策略。
5. 提供简版历史页查看最近会话摘要。

### 代码实现注意事项

- 原图和分析缩略图分开存储。
- Room 中只存文件路径，不存大图二进制。
- 淘汰旧会话时同时删数据库记录和磁盘文件。
- 存储和清理逻辑要放后台线程。

## Step 10. 测试与小米/红米专项验证

### 行动路径

1. 做单元测试：
   - 模板解析
   - 状态机切换
   - 参数裁剪逻辑
   - 会话淘汰策略
2. 做接口测试：
   - 超时
   - 空建议参数
   - 非法响应
   - 达标返回
3. 做真机测试，至少覆盖不同档位的小米 / 红米设备。
4. 记录启动耗时、预览帧率、评分延迟、内存和温升。
5. 优先保障预览稳定，其次才是评分完整度。

### 代码实现注意事项

- 低端机上评分失败可以接受，预览卡顿不可接受。
- 连续预览 5 分钟内不能明显掉帧。
- 前后台切换、权限中断、录音权限缺失都要覆盖。
- 日志中必须区分相机错误、姿态错误、评分错误。

## 5. 客户端核心类型建议

```kotlin
data class DeviceCapability(
    val brand: String,
    val model: String,
    val lensFacing: Int,
    val exposureRange: IntRange?,
    val supportedAfModes: List<Int>,
    val supportedAwbModes: List<Int>,
    val zoomSupported: Boolean,
    val flashSupported: Boolean
)

data class CaptureTemplate(
    val templateId: String,
    val name: String,
    val subjectCount: Int,
    val scoreThreshold: Float,
    val compositionFrame: CompositionFrame,
    val poseRules: List<PoseRule>,
    val defaultStrategy: DefaultCameraStrategy,
    val promptPhrases: List<String>
)

data class ScoringTick(
    val timestampMs: Long,
    val templateId: String,
    val params: CameraParams,
    val poseSummary: PoseSummary?,
    val previewImagePath: String?
)

data class AestheticScoreResponse(
    val score: Float,
    val reasonTags: List<String>,
    val suggestedParams: CameraParamsPatch?,
    val thresholdReached: Boolean,
    val guidanceText: String?
)
```

## 6. 模板配置示例

```json
[
  {
    "templateId": "selfie_basic",
    "name": "自拍",
    "subjectCount": 1,
    "scoreThreshold": 0.82,
    "compositionFrame": {
      "left": 0.18,
      "top": 0.16,
      "right": 0.82,
      "bottom": 0.84,
      "style": "white"
    },
    "poseRules": [
      "face_centered",
      "eyes_visible",
      "head_tilt_small"
    ],
    "defaultStrategy": {
      "preferFrontCamera": true,
      "exposureBias": 1,
      "enableSoftZoom": false
    },
    "promptPhrases": [
      "左移一点",
      "抬头一点",
      "保持不动"
    ]
  }
]
```

## 7. 评分接口草案

### 请求

```json
{
  "templateId": "selfie_basic",
  "deviceInfo": {
    "brand": "Xiaomi",
    "model": "23127PN0CC",
    "sdkInt": 34
  },
  "cameraParams": {
    "exposureCompensation": 1,
    "awbMode": "AUTO",
    "afMode": "CONTINUOUS_PICTURE",
    "zoomRatio": 1.0
  },
  "poseSummary": {
    "subjectCount": 1,
    "centerOffsetX": -0.08,
    "centerOffsetY": 0.03,
    "bodyScale": 0.62,
    "headPitch": 4.2,
    "headYaw": -2.1
  },
  "historyContext": {
    "recentScores": [0.71, 0.74, 0.73],
    "recentParamChanges": [
      "exposure:+1"
    ]
  },
  "frameImageBase64": "..."
}
```

### 响应

```json
{
  "score": 0.81,
  "reasonTags": [
    "face_well_centered",
    "lighting_slightly_low"
  ],
  "suggestedParams": {
    "exposureCompensation": 2
  },
  "thresholdReached": false,
  "guidanceText": "抬头一点"
}
```

## 8. 目录建议

```text
Shotune/
  app/
    src/main/java/com/shotune/
      analysis/
      camera/
      data/
      pose/
      scoring/
      session/
      template/
      tuning/
      tts/
      ui/
```

## 9. 首版里程碑建议

### Milestone A. 相机底座跑通

- 打开前摄预览
- 完成拍照
- 读到设备能力

### Milestone B. 本地引导跑通

- 取景框显示
- 姿态识别输出
- TTS 提示节流

### Milestone C. 云端闭环跑通

- 每秒采样
- 评分接口联调
- 自动调参状态机

### Milestone D. 记录与验收

- 保存最近 10 次会话
- 历史页展示
- 真机兼容性回归

## 10. 仍需确认的问题

1. 首版云端评分是你自建模型服务，还是先接第三方多模态模型 API。
2. 是否需要加入轻度美颜、磨皮、肤色调整；当前方案默认不做。
3. 双人模板是否要求两个人都进入同一规则框，还是允许一主一辅。
4. 语音提示是否要支持普通话之外的方言或英文；当前方案默认普通话。
5. 是否需要离线兜底评分；当前方案默认无离线评分，仅保留本地姿态引导。

