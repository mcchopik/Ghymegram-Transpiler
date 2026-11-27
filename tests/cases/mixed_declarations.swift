import Foundation

public enum Alignment {
    case leading
    case trailing
}

let defaultAlignment: Alignment = Alignment.leading
var currentAlignment: Alignment = Alignment.trailing

func describe(alignment: Alignment) {
    switch alignment {
    case .leading:
        record("left")
    case .trailing:
        record("right")
    default:
        record("center")
    }
}
