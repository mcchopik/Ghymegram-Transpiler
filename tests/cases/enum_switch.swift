import Foundation

public enum NetworkState {
    case idle
    case loading
    case failed
}

func trackState(state: NetworkState) {
    switch state {
    case .idle:
        trackEvent("idle")
    case .loading:
        trackEvent("loading")
    case .failed:
        trackEvent("failed")
    default:
        trackEvent("other")
    }
}
