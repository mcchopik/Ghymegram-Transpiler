import Foundation

let maybeCount: Int? = nil
var cachedName: String? = "guest"
let wrappedCount: Optional<Int> = 42

func resolveCount(fallback: Int?) -> Int? {
    return fallback
}
