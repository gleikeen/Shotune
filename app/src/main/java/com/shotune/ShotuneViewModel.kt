package com.shotune

import android.app.Application
import androidx.camera.core.CameraSelector
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.shotune.template.CaptureTemplate
import com.shotune.template.TemplateRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class ShotuneUiState(
    val templates: List<CaptureTemplate> = emptyList(),
    val selectedTemplateId: String? = null,
    val lensFacing: Int = CameraSelector.LENS_FACING_FRONT,
    val guidanceText: String = "请将主体对准引导框",
    val lastCapturePath: String? = null,
)

class ShotuneViewModel(application: Application) : AndroidViewModel(application) {
    private val repository = TemplateRepository(application)
    private val _uiState = MutableStateFlow(ShotuneUiState())
    val uiState: StateFlow<ShotuneUiState> = _uiState.asStateFlow()

    init {
        viewModelScope.launch {
            val templates = repository.loadTemplates()
            _uiState.update { current ->
                current.copy(
                    templates = templates,
                    selectedTemplateId = templates.firstOrNull()?.id,
                    lensFacing = templates.firstOrNull()?.defaultLensFacing
                        ?: CameraSelector.LENS_FACING_FRONT,
                    guidanceText = templates.firstOrNull()?.guidanceText ?: current.guidanceText,
                )
            }
        }
    }

    fun selectTemplate(template: CaptureTemplate) {
        _uiState.update {
            it.copy(
                selectedTemplateId = template.id,
                lensFacing = template.defaultLensFacing,
                guidanceText = template.guidanceText,
            )
        }
    }

    fun toggleLensFacing() {
        _uiState.update {
            val nextLens = if (it.lensFacing == CameraSelector.LENS_FACING_FRONT) {
                CameraSelector.LENS_FACING_BACK
            } else {
                CameraSelector.LENS_FACING_FRONT
            }
            it.copy(lensFacing = nextLens)
        }
    }

    fun updateGuidanceText(message: String) {
        _uiState.update { it.copy(guidanceText = message) }
    }

    fun onPhotoSaved(path: String) {
        _uiState.update { it.copy(lastCapturePath = path) }
    }
}
