package com.exteragram.messenger.ios

enum class NetworkState {
    IDLE,
    LOADING,
    FAILED,
}

object IosMetrics {
    fun trackState(state: NetworkState): Unit {
        when (state) {
            , IDLE -> trackEvent("idle")
            , LOADING -> trackEvent("loading")
            , FAILED -> trackEvent("failed")
            else -> trackEvent("other")
        }
    }
}
