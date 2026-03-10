package com.shotune.template

import android.app.Application
import androidx.camera.core.CameraSelector
import org.json.JSONArray

class TemplateRepository(
    private val application: Application,
) {
    fun loadTemplates(): List<CaptureTemplate> {
        val json = application.assets.open("templates.json").bufferedReader().use { it.readText() }
        val array = JSONArray(json)
        return buildList {
            for (index in 0 until array.length()) {
                val item = array.getJSONObject(index)
                add(
                    CaptureTemplate(
                        id = item.getString("id"),
                        name = item.getString("name"),
                        description = item.getString("description"),
                        subjectCount = item.getInt("subjectCount"),
                        scoreThreshold = item.getDouble("scoreThreshold").toFloat(),
                        frameStyle = if (item.getString("frameStyle").equals("black", ignoreCase = true)) {
                            FrameStyle.BLACK
                        } else {
                            FrameStyle.WHITE
                        },
                        defaultLensFacing = if (
                            item.getString("defaultLensFacing").equals("back", ignoreCase = true)
                        ) {
                            CameraSelector.LENS_FACING_BACK
                        } else {
                            CameraSelector.LENS_FACING_FRONT
                        },
                        guidanceText = item.getString("guidanceText"),
                    ),
                )
            }
        }
    }
}
