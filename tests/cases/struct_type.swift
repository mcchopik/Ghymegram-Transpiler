import Foundation

public struct MessageSize {
    let width: CGFloat
    let height: CGFloat
    var lineCount: Int
}

func widthDelta(first: CGFloat, second: CGFloat) -> CGFloat {
    return first - second
}
