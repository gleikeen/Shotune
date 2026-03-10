package com.shotune.ui

import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.shotune.ShotuneUiState
import com.shotune.ShotuneViewModel
import com.shotune.camera.ShotuneCameraController
import com.shotune.ui.screen.CaptureScreen
import com.shotune.ui.screen.TemplateListScreen
import com.shotune.ui.theme.ShotuneTheme

private const val ROUTE_TEMPLATES = "templates"
private const val ROUTE_CAPTURE = "capture"

@Composable
fun ShotuneApp(
    viewModel: ShotuneViewModel,
    cameraController: ShotuneCameraController,
) {
    val navController = rememberNavController()
    val uiState by viewModel.uiState.collectAsState()

    ShotuneTheme {
        NavHost(
            navController = navController,
            startDestination = ROUTE_TEMPLATES,
        ) {
            composable(ROUTE_TEMPLATES) {
                TemplateListScreen(
                    uiState = uiState,
                    onTemplateSelected = { template ->
                        viewModel.selectTemplate(template)
                        navController.navigate(ROUTE_CAPTURE)
                    },
                )
            }
            composable(ROUTE_CAPTURE) {
                CaptureScreen(
                    uiState = uiState,
                    cameraController = cameraController,
                    onBack = { navController.popBackStack() },
                    onToggleLens = viewModel::toggleLensFacing,
                    onPhotoSaved = viewModel::onPhotoSaved,
                )
            }
        }
    }
}
