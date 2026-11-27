// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "SwiftToKotlin",
    dependencies: [
        .package(url: "https://github.com/swiftlang/swift-syntax.git", from: "509.0.0"),
    ],
    targets: [
        .executableTarget(
            name: "SwiftToKotlin",
            dependencies: [
                .product(name: "SwiftSyntax", package: "swift-syntax"),
                .product(name: "SwiftParser", package: "swift-syntax"),
            ]
        ),
    ]
)
