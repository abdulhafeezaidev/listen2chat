package com.listen2chat.api

/**
 * Unidirectional state machine governing a single Listen2Chat translation & playback session.
 * Preserves the original English text across all failure states (G3 Spike 4 invariant).
 */
sealed interface ListenSessionState {
    data object Idle : ListenSessionState

    data class AwaitingConsent(
        val originalText: String,
        val requiresCloudTtsDisclosure: Boolean,
    ) : ListenSessionState

    data class Translating(
        val originalText: String,
        val correlationId: String,
    ) : ListenSessionState

    data class ReadyToPlay(
        val originalText: String,
        val translatedUrduText: String,
        val disclosureLabel: String,
        val speechRate: Float = 1.0f,
    ) : ListenSessionState

    data class Playing(
        val translatedUrduText: String,
        val chunkIndex: Int,
        val totalChunks: Int,
        val isPaused: Boolean = false,
    ) : ListenSessionState

    data class Failed(
        val originalText: String,
        val errorCategory: String,
        val recoverable: Boolean = true,
    ) : ListenSessionState
}
