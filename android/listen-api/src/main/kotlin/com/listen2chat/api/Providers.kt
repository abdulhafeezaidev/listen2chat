package com.listen2chat.api

/**
 * ADR-006 translation provider contract.
 */
interface TranslationProvider {
    val providerId: String
    suspend fun translate(payload: ListenMessagePayload, consentConfirmed: Boolean): TranslatedMessage
}

data class TranslatedMessage(
    val translatedText: String,
    val sourceLang: String,
    val targetLang: String,
    val providerId: String,
    val disclosureLabel: String,
    val correlationId: String,
)

/**
 * ADR-007 speech provider capability model decoupling offline Android ur-PK TTS
 * from explicitly disclosed Cloud Urdu TTS.
 */
enum class SpeechBackendMode {
    LOCAL_OFFLINE_ONLY,
    DISCLOSED_CLOUD_TTS,
}

data class SpeechCapabilities(
    val mode: SpeechBackendMode,
    val supportsUrPkOffline: Boolean,
    val requiresNetworkDisclosure: Boolean,
)

interface SpeechProvider {
    val capabilities: SpeechCapabilities
    suspend fun speak(urduText: String, speechRate: Float = 1.0f)
    fun pause()
    fun resume()
    fun stop()
}
