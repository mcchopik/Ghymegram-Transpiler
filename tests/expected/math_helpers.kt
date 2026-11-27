package com.exteragram.messenger.ios


object IosMetrics {
    val pixel: Float = 0.5f
    fun clamp(value: Float): Unit {
        return kotlin.math.max(kotlin.math.min(value, 1.0f), 0.0f)
    }
    fun magnitude(a: Float, b: Float): Unit {
        return kotlin.math.abs((a - b))
    }
}
