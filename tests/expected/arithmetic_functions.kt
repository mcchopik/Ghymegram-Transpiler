package com.exteragram.messenger.ios


object IosMetrics {
    fun add(a: Int, b: Int): Unit {
        return (a + b)
    }
    fun scaledArea(width: Float, height: Float): Unit {
        val product = (width * height)
        return (product / 2.0f)
    }
    fun difference(total: Int, used: Int): Unit {
        return (total - used)
    }
}
