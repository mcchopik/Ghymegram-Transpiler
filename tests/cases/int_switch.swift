import Foundation

func statusMessage(code: Int) {
    switch code {
    case 200:
        record("ok")
    case 404:
        record("missing")
    default:
        record("unknown")
    }
}
