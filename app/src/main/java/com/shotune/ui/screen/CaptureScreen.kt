package com.shotune.ui.screen

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.Cameraswitch
import androidx.compose.material.icons.rounded.CameraAlt
import androidx.compose.material3.Button
import androidx.compose.material3.FilledIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.shotune.ShotuneUiState
import com.shotune.camera.CameraPreview
import com.shotune.camera.ShotuneCameraController
import com.shotune.template.FrameStyle

@Composable
fun CaptureScreen(
    uiState: ShotuneUiState,
    cameraController: ShotuneCameraController,
    onBack: () -> Unit,
    onToggleLens: () -> Unit,
    onPhotoSaved: (String) -> Unit,
) {
    val context = LocalContext.current
    val selectedTemplate = uiState.templates.firstOrNull { it.id == uiState.selectedTemplateId }
    var isCameraGranted by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                PackageManager.PERMISSION_GRANTED,
        )
    }
    var captureStatus by remember { mutableStateOf<String?>(null) }
    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission(),
    ) { granted ->
        isCameraGranted = granted
    }

    LaunchedEffect(Unit) {
        if (!isCameraGranted) {
            permissionLauncher.launch(Manifest.permission.CAMERA)
        }
    }

    Surface(modifier = Modifier.fillMaxSize()) {
        if (selectedTemplate == null) {
            MissingTemplateState(onBack = onBack)
            return@Surface
        }

        if (!isCameraGranted) {
            PermissionState(onGrant = { permissionLauncher.launch(Manifest.permission.CAMERA) })
            return@Surface
        }

        Box(modifier = Modifier.fillMaxSize()) {
            CameraPreview(
                controller = cameraController,
                lensFacing = uiState.lensFacing,
                modifier = Modifier.fillMaxSize(),
            )
            TemplateOverlay(
                frameStyle = selectedTemplate.frameStyle,
                modifier = Modifier.fillMaxSize(),
            )
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(20.dp),
                verticalArrangement = Arrangement.SpaceBetween,
            ) {
                HeaderBar(
                    templateName = selectedTemplate.name,
                    lensFacing = uiState.lensFacing,
                    onBack = onBack,
                    onToggleLens = onToggleLens,
                )
                Column(
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    GuidancePanel(
                        templateName = selectedTemplate.name,
                        guidanceText = uiState.guidanceText,
                        lastCapturePath = uiState.lastCapturePath,
                        captureStatus = captureStatus,
                    )
                    CaptureControls(
                        onCapture = {
                            captureStatus = "正在保存照片..."
                            cameraController.capturePhoto { result ->
                                result.fold(
                                    onSuccess = { path ->
                                        onPhotoSaved(path)
                                        captureStatus = "已保存"
                                    },
                                    onFailure = { error ->
                                        captureStatus = "保存失败: ${error.message}"
                                    },
                                )
                            }
                        },
                    )
                }
            }
        }
    }
}

@Composable
private fun HeaderBar(
    templateName: String,
    lensFacing: Int,
    onBack: () -> Unit,
    onToggleLens: () -> Unit,
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        FilledIconButton(onClick = onBack) {
            Icon(Icons.AutoMirrored.Rounded.ArrowBack, contentDescription = "返回")
        }
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                text = templateName,
                style = MaterialTheme.typography.titleLarge,
                color = Color.White,
                fontWeight = FontWeight.SemiBold,
            )
            Text(
                text = if (lensFacing == CameraSelector.LENS_FACING_FRONT) "前摄" else "后摄",
                style = MaterialTheme.typography.labelLarge,
                color = Color.White.copy(alpha = 0.85f),
            )
        }
        FilledIconButton(onClick = onToggleLens) {
            Icon(Icons.Rounded.Cameraswitch, contentDescription = "切换镜头")
        }
    }
}

@Composable
private fun GuidancePanel(
    templateName: String,
    guidanceText: String,
    lastCapturePath: String?,
    captureStatus: String?,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(
                color = Color.Black.copy(alpha = 0.55f),
                shape = RoundedCornerShape(24.dp),
            )
            .padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(
            text = "$templateName 模板已激活",
            style = MaterialTheme.typography.titleMedium,
            color = Color.White,
            fontWeight = FontWeight.SemiBold,
        )
        Text(
            text = guidanceText,
            style = MaterialTheme.typography.bodyLarge,
            color = Color.White,
        )
        Text(
            text = "评分与自动调参下一轮接入；当前版本先保证模板、预览和手动拍照链路可用。",
            style = MaterialTheme.typography.bodyMedium,
            color = Color.White.copy(alpha = 0.75f),
        )
        captureStatus?.let {
            Text(
                text = it,
                style = MaterialTheme.typography.labelLarge,
                color = MaterialTheme.colorScheme.tertiary,
            )
        }
        lastCapturePath?.let {
            Text(
                text = "最近保存: $it",
                style = MaterialTheme.typography.labelSmall,
                color = Color.White.copy(alpha = 0.72f),
            )
        }
    }
}

@Composable
private fun CaptureControls(
    onCapture: () -> Unit,
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        FilledIconButton(
            onClick = onCapture,
            modifier = Modifier.size(84.dp),
            shape = CircleShape,
        ) {
            Icon(
                imageVector = Icons.Rounded.CameraAlt,
                contentDescription = "拍照",
                modifier = Modifier.size(36.dp),
            )
        }
    }
}

@Composable
private fun PermissionState(
    onGrant: () -> Unit,
) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                text = "需要相机权限才能继续",
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.SemiBold,
            )
            Spacer(modifier = Modifier.height(12.dp))
            Button(onClick = onGrant) {
                Text("授权相机")
            }
        }
    }
}

@Composable
private fun MissingTemplateState(
    onBack: () -> Unit,
) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                text = "没有选中的模板",
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.SemiBold,
            )
            Spacer(modifier = Modifier.height(12.dp))
            Button(onClick = onBack) {
                Text("返回模板页")
            }
        }
    }
}

@Composable
private fun TemplateOverlay(
    frameStyle: FrameStyle,
    modifier: Modifier = Modifier,
) {
    val strokeColor = if (frameStyle == FrameStyle.WHITE) Color.White else Color.Black
    Canvas(modifier = modifier) {
        val width = size.width * 0.68f
        val height = size.height * 0.46f
        val left = (size.width - width) / 2f
        val top = (size.height - height) / 2f
        val corner = 42.dp.toPx()
        val stroke = 6.dp.toPx()

        drawRoundRect(
            color = strokeColor.copy(alpha = 0.9f),
            topLeft = Offset(left, top),
            size = Size(width, height),
            cornerRadius = androidx.compose.ui.geometry.CornerRadius(corner, corner),
            style = Stroke(width = stroke),
        )

        drawLine(
            color = strokeColor.copy(alpha = 0.5f),
            start = Offset(size.width / 2f, top - 28.dp.toPx()),
            end = Offset(size.width / 2f, top - 8.dp.toPx()),
            strokeWidth = 4.dp.toPx(),
            cap = StrokeCap.Round,
        )
    }
}
