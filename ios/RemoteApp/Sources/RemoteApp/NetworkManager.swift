import Foundation

/// Model perintah yang dikirim ke Windows server via TCP.
struct RemoteCommand: Codable {
    enum CommandType: String, Codable {
        case key = "key"
        case mouse = "mouse"
    }

    let type: CommandType

    // Key command
    let vk: Int?
    let action: String? // "down" | "up"

    // Mouse command
    let x: Int?
    let y: Int?
    let button: String? // "left" | "right" | "middle"

    // MARK: - Key helpers

    static func keyDown(vk: Int) -> RemoteCommand {
        RemoteCommand(type: .key, vk: vk, action: "down", x: nil, y: nil, button: nil)
    }

    static func keyUp(vk: Int) -> RemoteCommand {
        RemoteCommand(type: .key, vk: vk, action: "up", x: nil, y: nil, button: nil)
    }

    // MARK: - Mouse helpers

    static func mouseMove(x: Int, y: Int) -> RemoteCommand {
        RemoteCommand(type: .mouse, vk: nil, action: "move", x: x, y: y, button: nil)
    }

    static func mouseClick(button: String) -> RemoteCommand {
        RemoteCommand(type: .mouse, vk: nil, action: "click", x: nil, y: nil, button: button)
    }

    func jsonData() throws -> Data {
        let encoder = JSONEncoder()
        return try encoder.encode(self)
    }
}

/// Kesalahan jaringan klien iOS.
enum NetworkError: Error, LocalizedError {
    case notConnected
    case connectionFailed(Error)
    case sendFailed(Error)
    case invalidResponse

    var errorDescription: String? {
        switch self {
        case .notConnected: return "Not connected to Windows server"
        case .connectionFailed(let e): return "Connection failed: \(e.localizedDescription)"
        case .sendFailed(let e): return "Send failed: \(e.localizedDescription)"
        case .invalidResponse: return "Invalid response from server"
        }
    }
}

/// Manajer koneksi TCP ke Windows server.
actor NetworkManager {
    private var inputStream: InputStream?
    private var outputStream: OutputStream?
    private var isConnected = false
    private var host: String = ""
    private var port: Int = 0

    /// Status koneksi untuk ditampilkan di UI.
    var connectionStatus: String {
        isConnected ? "Connected" : "Disconnected"
    }

    /// Hubungkan ke Windows server.
    func connect(host: String, port: Int) async throws {
        self.host = host
        self.port = port

        var readStream: Unmanaged<CFReadStream>?
        var writeStream: Unmanaged<CFWriteStream>?

        CFStreamCreatePairWithSocketToHost(
            nil,
            host as CFString,
            UInt32(port),
            &readStream,
            &writeStream
        )

        guard let input = readStream?.takeRetainedValue(),
              let output = writeStream?.takeRetainedValue() else {
            throw NetworkError.connectionFailed(NSError(domain: "NetworkManager", code: -1, userInfo: [NSLocalizedDescriptionKey: "Cannot create streams"]))
        }

        inputStream = input
        outputStream = output

        CFReadStreamSetDispatchQueue(input, DispatchQueue.global())
        CFWriteStreamSetDispatchQueue(output, DispatchQueue.global())

        CFReadStreamOpen(input)
        CFWriteStreamOpen(output)

        // Tunggu sampai stream siap (maksimal 5 detik)
        let start = Date()
        while CFReadStreamGetStatus(input) != .open && CFWriteStreamGetStatus(output) != .open {
            if Date().timeIntervalSince(start) > 5.0 {
                CFReadStreamClose(input)
                CFWriteStreamClose(output)
                throw NetworkError.connectionFailed(NSError(domain: "NetworkManager", code: -2, userInfo: [NSLocalizedDescriptionKey: "Connection timeout"]))
            }
            try? await Task.sleep(nanoseconds: 100_000_000) // 0.1 detik
        }

        isConnected = true
    }

    /// Putuskan koneksi.
    func disconnect() {
        if let input = inputStream {
            CFReadStreamClose(input)
            inputStream = nil
        }
        if let output = outputStream {
            CFWriteStreamClose(output)
            outputStream = nil
        }
        isConnected = false
    }

    /// Kirim perintah ke Windows server.
    func send(_ command: RemoteCommand) async throws {
        guard isConnected, let output = outputStream else {
            throw NetworkError.notConnected
        }

        let data = try command.jsonData()
        let bytes = [UInt8](data)

        var written = 0
        while written < bytes.count {
            let result = bytes.withUnsafeBufferPointer { buffer in
                output.write(buffer.baseAddress! + written, maxLength: bytes.count - written)
            }
            if result < 0 {
                throw NetworkError.sendFailed(NSError(domain: "NetworkManager", code: -3, userInfo: [NSLocalizedDescriptionKey: "Stream write error"]))
            }
            written += result
        }
    }
}

/// Shared instance untuk diakses dari SwiftUI.
let networkManager = NetworkManager()
