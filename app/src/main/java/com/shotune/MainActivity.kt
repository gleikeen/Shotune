package com.shotune

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import com.shotune.camera.ShotuneCameraController
import com.shotune.ui.ShotuneApp

class MainActivity : ComponentActivity() {
    private val viewModel: ShotuneViewModel by viewModels()
    private lateinit var cameraController: ShotuneCameraController

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        cameraController = ShotuneCameraController(applicationContext)

        setContent {
            ShotuneApp(
                viewModel = viewModel,
                cameraController = cameraController,
            )
        }
    }

    override fun onDestroy() {
        if (::cameraController.isInitialized) {
            cameraController.shutdown()
        }
        super.onDestroy()
    }
}
