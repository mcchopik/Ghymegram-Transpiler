package com.exteragram.messenger.ios


object IosMetrics {
    fun increment(value: Int): Unit {
        return (value + 1)
    }
    fun reset(): Unit {
    }
    fun doubleValue(x: Int): Unit {
        return (x * 2)
    }
}
