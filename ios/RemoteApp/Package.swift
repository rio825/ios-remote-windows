// swift-tools-version: 5.7
import PackageDescription

let package = Package(
    name: "RemoteApp",
    products: [
        .executable(name: "RemoteApp", targets: ["RemoteApp"]),
    ],
    dependencies: [],
    targets: [
        .executableTarget(
            name: "RemoteApp",
            dependencies: [],
            path: "Sources/RemoteApp"
        ),
    ]
)
