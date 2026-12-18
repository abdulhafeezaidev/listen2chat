package com.listen2chat.feature

import com.listen2chat.api.ListenMessagePayload

/**
 * Enforces explicit per-message user consent before any text leaves the device.
 */
fun interface PrivacyConsentGate {
    suspend fun requestConsent(request: ConsentRequest): ConsentDecision
}

data class ConsentRequest(
    val charLength: Int,
    val destinationLabel: String,
    val includesCloudTts: Boolean,
) {
    companion object {
        fun fromPayload(payload: ListenMessagePayload, includesCloudTts: Boolean): ConsentRequest =
            ConsentRequest(
                charLength = payload.text.length,
                destinationLabel = "Listen2Chat Cloud Translation (English -> Urdu)",
                includesCloudTts = includesCloudTts,
            )
    }
}

enum class ConsentDecision {
    APPROVED,
    DENIED,
}
