package com.shotune.template

import androidx.camera.core.CameraSelector

enum class FrameStyle {
    WHITE,
    BLACK,
}

data class CaptureTemplate(
    val id: String,
    val name: String,
    val description: String,
    val subjectCount: Int,
    val scoreThreshold: Float,
    val frameStyle: FrameStyle,
    val defaultLensFacing: Int,
    val guidanceText: String,
) {
    val lensLabel: String
        get() = if (defaultLensFacing == CameraSelector.LENS_FACING_FRONT) "前摄优先" else "后摄优先"
}
