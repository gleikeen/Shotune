# Shotune

> Android 智能自拍拍照 App，面向前摄自拍场景的实时拍摄辅助工具。

Shotune 希望把“构图提示 + 姿态引导 + 审美评分 + 相机微调”串成一个拍摄闭环：用户打开前摄后，应用会持续分析当前画面，在本地完成姿态与构图判断，并结合云端评分结果给出短句提示；当画面达到目标阈值时，再提醒用户手动按下快门。

## English Overview

Shotune is an Android camera app concept focused on guided selfies. It combines local pose detection, composition guidance, cloud-based aesthetic scoring, and safe camera parameter tuning into a real-time capture loop. The first release is planned for `Android 10+`, with front-camera selfie scenarios and Xiaomi / Redmi compatibility as the main priority.

## 当前状态

- 项目目前处于方案设计阶段，仓库现阶段主要包含实施文档。
- 首版目标平台为 `Android 10+`，优先兼容 `小米 / 红米` 机型。
- 首版会先完成“前摄预览 -> 本地引导 -> 云端评分 -> 手动拍摄提示 -> 会话记录”这条主链路。

## 这个项目解决什么问题

常见自拍 App 更关注滤镜、美颜或拍后编辑，而 Shotune 更关注“拍之前”的决策辅助：

- 不知道人像是否居中、角度是否合适。
- 拍摄时很难同时观察表情、姿势、构图和曝光。
- 用户知道“拍得不对”，但不知道具体该怎么调整。
- 不同模板场景下，用户希望得到更明确的动作和站位指令。

Shotune 的目标不是替用户自动拍照，而是帮助用户更稳定地拍到“接近可发”的一张。

## 首版核心功能

| 功能 | 说明 |
| --- | --- |
| 前摄优先预览 | 默认进入前摄，支持基础拍照与镜头切换。 |
| 每秒采样分析 | 从预览流中按秒抽帧，做亮度、模糊、主体存在、重复帧等门控判断。 |
| 本地姿态识别 | 基于人体关键点检测主体位置、占比、肩线、头部姿态和稳定性。 |
| 构图框引导 | 根据模板叠加取景框，并判断人物是否偏左、偏右、过近、过远。 |
| 语音短句提示 | 例如“左移一点”“后退半步”“抬头一点”“保持不动”。 |
| 云端审美评分 | 将有效帧与姿态摘要、相机参数一起发送到评分接口，获得分数、标签和建议。 |
| 自动微调参数 | 在设备支持范围内，优先微调曝光补偿、AF/AWB 模式和轻微变焦。 |
| 达标后手动拍摄 | 当评分和姿态同时满足阈值时，进入 `Ready` 状态，提醒用户手动按快门。 |
| 会话记录 | 保存原图、最终参数、评分轨迹和提示轨迹，仅保留最近 10 次会话。 |

## 预期拍摄流程

1. 用户选择模板并打开拍摄页。
2. 应用启动前摄预览，并读取当前设备可用能力。
3. 系统每秒抽样一帧，先做本地图像质量和主体检测。
4. 本地姿态模块计算构图偏差，并给出实时提示。
5. 有效帧会发送到云端评分接口，返回分数、标签和建议参数。
6. 调参状态机根据最近趋势决定是否微调曝光、对焦、白平衡或轻微变焦。
7. 当姿态和评分同时达标时，应用提示用户手动拍摄。
8. 拍摄完成后保存图片与本次拍摄会话摘要。

## 首版模板

首版计划内置 4 类模板，全部走数据驱动配置：

- `自拍`：单人近景，强调脸部居中、视线稳定和基础曝光。
- `半身`：单人中景，兼顾主体比例、头肩角度和留白。
- `全身`：单人全身，强调人物完整进入构图框和站姿稳定。
- `双人`：双主体构图，重点判断左右平衡、主次关系和人物完整性。

## 技术方案

### 客户端技术栈

- UI：`Jetpack Compose`
- 架构：`MVVM + StateFlow + Coroutines`
- 相机：`CameraX + Camera2 Interop`
- 网络：`Retrofit + OkHttp`
- 本地存储：`Room`
- 后台任务：`WorkManager`
- 姿态识别：`MediaPipe Pose`

### 模块划分

- `app`：应用入口、导航、权限
- `camera`：预览、拍照、参数控制、设备能力探测
- `analysis`：采样、门控分析、上传载荷生成
- `pose`：关键点检测、构图偏差计算、姿态提示
- `scoring`：云端评分、超时控制、响应校验、降级逻辑
- `tuning`：自动调参状态机
- `template`：模板配置和默认策略
- `session`：拍摄会话持久化与最近记录淘汰
- `tts`：语音提示节流与播报

## 数据与隐私

- 首版默认仅在本地保留最近 `10` 次拍摄会话。
- 图片保存在应用私有目录，元数据使用 `Room` 保存。
- 首版默认没有离线审美评分，仅保留本地姿态引导能力。
- 首版默认不包含美颜、磨皮、肤色调整等后处理能力。

## 里程碑

### Milestone A. 相机底座

- 前摄预览跑通
- 拍照链路跑通
- 设备能力读取完成

### Milestone B. 本地引导

- 取景框叠加
- 姿态识别输出
- TTS 提示节流

### Milestone C. 云端闭环

- 每秒采样
- 评分接口联调
- 自动调参状态机

### Milestone D. 记录与验收

- 最近 10 次会话保存
- 历史页展示
- 小米 / 红米真机兼容性回归

## 仓库规划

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

## 开源说明

这个仓库会优先公开以下内容：

- Android 原生相机底座与兼容性处理
- 姿态引导与模板化构图规则
- 云端评分接口约定与客户端闭环
- 会话记录和调参状态机设计

如果你也在做自拍辅助、人像构图、CameraX 兼容性或移动端多模态引导，欢迎围绕这些方向提交 Issue 或 PR。

贡献说明见 [CONTRIBUTING.md](/Users/yangjipeng/github/Shotune/CONTRIBUTING.md)，项目采用 [MIT License](/Users/yangjipeng/github/Shotune/LICENSE)。
