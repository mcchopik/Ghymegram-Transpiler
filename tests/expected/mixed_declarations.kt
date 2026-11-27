package com.exteragram.messenger.ios

enum class Alignment {
    LEADING,
    TRAILING,
}

object IosMetrics {
    val defaultAlignment: Alignment = Alignment.LEADING
    var currentAlignment: Alignment = Alignment.TRAILING
    fun describe(alignment: Alignment): Unit {
        when (alignment) {
            , LEADING -> record("left")
            , TRAILING -> record("right")
            else -> record("center")
        }
    }
}
