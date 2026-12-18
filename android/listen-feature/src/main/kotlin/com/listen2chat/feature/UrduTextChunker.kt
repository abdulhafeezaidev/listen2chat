package com.listen2chat.feature

/**
 * ADR-001 sentence-aware Urdu text chunker enabling responsive pause/resume
 * and low time-to-first-audio with offline Android TextToSpeech.
 */
object UrduTextChunker {
    private val sentenceBoundary = Regex("(?<=[۔؟!.])\\s+")

    fun chunk(text: String, maxChunkChars: Int = 180): List<String> {
        val cleaned = text.trim()
        if (cleaned.isEmpty()) return emptyList()

        val result = mutableListOf<String>()
        for (sentence in cleaned.split(sentenceBoundary).map { it.trim() }.filter { it.isNotEmpty() }) {
            if (sentence.length <= maxChunkChars) {
                result += sentence
                continue
            }
            val current = StringBuilder()
            for (word in sentence.split(Regex("\\s+"))) {
                val projected = if (current.isEmpty()) word.length else current.length + 1 + word.length
                if (current.isNotEmpty() && projected > maxChunkChars) {
                    result += current.toString()
                    current.clear()
                }
                if (current.isNotEmpty()) current.append(' ')
                current.append(word)
            }
            if (current.isNotEmpty()) result += current.toString()
        }
        return result
    }
}
