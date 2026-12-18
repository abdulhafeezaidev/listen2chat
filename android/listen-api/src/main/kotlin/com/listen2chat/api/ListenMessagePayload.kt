package com.listen2chat.api

/**
 * ADR-003 minimal host-to-feature message handoff contract.
 *
 * Intentionally excludes chatId, sender identity, phone numbers, and metadata
 * so the Listen2Chat feature module never receives linkable conversation identifiers.
 */
data class ListenMessagePayload(
    val text: String,
    val sourceLanguageTag: String = "en",
    val targetLanguageTag: String = "ur-PK",
) {
    init {
        require(text.isNotBlank()) { "Message text must not be blank." }
        require(text.length <= MAX_CHARS) { "Message text exceeds $MAX_CHARS character limit." }
    }

    companion object {
        const val MAX_CHARS: Int = 4_000
    }
}
