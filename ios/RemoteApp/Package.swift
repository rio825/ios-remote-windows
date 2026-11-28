// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "RemoteApp",
    platforms: [.iOS(.v17)],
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
