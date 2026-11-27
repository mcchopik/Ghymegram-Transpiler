import Foundation

@objc public final class MetricsTracker: NSObject {
    @objc public func increment(value: Int) -> Int {
        return value + 1
    }

    @objc func reset() {
        resetCounter()
    }
}

@inline(__always) func doubleValue(x: Int) -> Int {
    return x * 2
}
