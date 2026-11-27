package com.exteragram.messenger.ios


object IosMetrics {
    fun statusMessage(code: Int): Unit {
        when (code) {
            200 -> record("ok")
            404 -> record("missing")
            else -> record("unknown")
        }
    }
}
