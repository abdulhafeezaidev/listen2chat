package com.listen2chat.demo

import com.listen2chat.api.ListenMessagePayload

/**
 * Synthetic Pakistani-context English chat messages for `:demo-host` integration
 * and TalkBack accessibility verification. Never uses real private chats.
 */
object DemoMessageCatalog {
    val samples: List<ListenMessagePayload> = listOf(
        ListenMessagePayload(text = "Salam! I will reach Liberty Chowk by 6:30 PM."),
        ListenMessagePayload(text = "Please bring the electricity bill receipt tomorrow morning."),
        ListenMessagePayload(text = "Class is online today. Join the link at 9:00 AM sharp."),
        ListenMessagePayload(
            text = "Traffic is heavy near Rawalpindi stadium due to the cricket match. " +
                "Take the alternate route via Islamabad Highway."
        ),
    )
}
