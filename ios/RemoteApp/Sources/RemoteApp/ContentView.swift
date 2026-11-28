import SwiftUI

struct ContentView: View {
    @State private var host: String = "192.168.1.100"
    @State private var port: String = "8765"
    @State private var status: String = "Disconnected"
    @State private var isConnecting: Bool = false

    var body: some View {
        NavigationStack {
            VStack(spacing: 20) {
                // Status
                HStack {
                    Circle()
                        .fill(status == "Connected" ? Color.green : Color.red)
                        .frame(width: 12, height: 12)
                    Text(status)
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }

                // Koneksi
                VStack(spacing: 10) {
                    TextField("Windows IP", text: $host)
                        .textFieldStyle(.roundedBorder)
                        .keyboardType(.numbersAndPunctuation)
                    TextField("Port", text: $port)
                        .textFieldStyle(.roundedBorder)
                        .keyboardType(.numberPad)
                }
                .padding(.horizontal)

                Button(action: toggleConnection) {
                    Text(isConnecting ? "Connecting..." : (status == "Connected" ? "Disconnect" : "Connect"))
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.borderedProminent)
                .disabled(isConnecting)
                .padding(.horizontal)

                Divider()

                // Kontrol cepat
                VStack(spacing: 15) {
                    Text("Quick Controls")
                        .font(.headline)

                    HStack(spacing: 15) {
                        controlButton(label: "W", icon: "arrow.up")
                        controlButton(label: "A", icon: "arrow.left")
                        controlButton(label: "S", icon: "arrow.down")
                        controlButton(label: "D", icon: "arrow.right")
                    }

                    HStack(spacing: 15) {
                        controlButton(label: "SPACE", icon: "space.bar")
                        controlButton(label: "ESC", icon: "escape")
                    }

                    HStack(spacing: 15) {
                        controlButton(label: "SHIFT", icon: "shift")
                        controlButton(label: "CTRL", icon: "control")
                        controlButton(label: "ALT", icon: "option")
                    }
                }
                .padding()

                Spacer()

                NavigationLink("Keymap Settings", destination: KeymapSettingsView())
                    .buttonStyle(.bordered)
                    .padding(.bottom)
            }
            .navigationTitle("Remote Control")
        }
    }

    private func controlButton(label: String, icon: String) -> some View {
        Button {
            Task {
                await sendKey(label: label)
            }
        } label: {
            VStack {
                Image(systemName: icon)
                    .font(.title2)
                Text(label)
                    .font(.caption2)
            }
            .frame(width: 60, height: 70)
        }
        .buttonStyle(.bordered)
        .disabled(status != "Connected")
    }

    private func sendKey(label: String) async {
        guard let vk = await keymapManager.vk(for: label) else { return }
        do {
            try await networkManager.send(.keyDown(vk: vk))
            try await networkManager.send(.keyUp(vk: vk))
        } catch {
            print("Send error: \(error)")
        }
    }

    private func toggleConnection() {
        isConnecting = true
        Task {
            do {
                if status == "Connected" {
                    networkManager.disconnect()
                    await MainActor.run {
                        status = "Disconnected"
                        isConnecting = false
                    }
                } else {
                    guard let portNum = Int(port) else {
                        await MainActor.run {
                            status = "Invalid port"
                            isConnecting = false
                        }
                        return
                    }
                    try await networkManager.connect(host: host, port: portNum)
                    await MainActor.run {
                        status = "Connected"
                        isConnecting = false
                    }
                }
            } catch {
                await MainActor.run {
                    status = "Error: \(error.localizedDescription)"
                    isConnecting = false
                }
            }
        }
    }
}

struct KeymapSettingsView: View {
    @State private var labels: [String] = []
    @State private var customVK: [String: String] = [:]

    var body: some View {
        List {
            ForEach(labels, id: \.self) { label in
                HStack {
                    Text(label)
                    Spacer()
                    TextField("VK", text: Binding(
                        get: { customVK[label] ?? "" },
                        set: { newValue in
                            customVK[label] = newValue
                            if let vk = Int(newValue) {
                                Task {
                                    await keymapManager.set(vk, for: label)
                                }
                            }
                        }
                    ))
                    .textFieldStyle(.roundedBorder)
                    .keyboardType(.numberPad)
                    .frame(width: 60)
                }
            }
        }
        .navigationTitle("Keymap")
        .task {
            labels = await keymapManager.labels
        }
    }
}

#Preview {
    ContentView()
}
