package com.listen2chat.feature

/**
 * ADR-008 allowlist-only telemetry event schema for Android.
 * Structurally prevents message content or raw exception strings from reaching Logcat.
 */
data class TelemetryEvent(
    val eventName: String,
    val correlationId: String,
    val status: String,
    val charLengthBucket: String,
    val errorCategory: String? = null,
    val providerCategory: String? = null,
    val timeToFirstAudioMs: Long? = null,
    val endToEndLatencyMs: Long? = null,
)

interface RedactedLogger {
    fun log(event: TelemetryEvent)

    companion object {
        fun bucketLength(length: Int): String = when {
            length <= 50 -> "0-50"
            length <= 200 -> "51-200"
            length <= 1000 -> "201-1000"
            else -> "1001-4000"
        }
    }
}
