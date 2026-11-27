import Foundation

let pixel: CGFloat = UIScreenPixel

func clamp(value: CGFloat) -> CGFloat {
    return max(min(value, 1.0), 0.0)
}

func magnitude(a: CGFloat, b: CGFloat) -> CGFloat {
    return abs(a - b)
}
