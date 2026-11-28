import SwiftUI

/// Manajer keymap yang bisa dikonfigurasi pengguna.
/// Setiap tombol di UI dapat di-map ke Virtual Key Code (VK) Windows.
actor KeymapManager {
    private var keyMap: [String: Int] = [
        "W": 0x11,   // VK_W
        "A": 0x1E,   // VK_A
        "S": 0x1F,   // VK_S
        "D": 0x20,   // VK_D
        "SPACE": 0x39, // VK_SPACE
        "ESC": 0x01, // VK_ESCAPE
        "SHIFT": 0x2A, // VK_SHIFT
        "CTRL": 0x1D,  // VK_CONTROL
        "ALT": 0x38,   // VK_MENU
    ]

    /// Dapatkan VK untuk label tombol.
    func vk(for label: String) -> Int? {
        keyMap[label]
    }

    /// Set custom VK untuk label tombol.
    func set(_ vk: Int, for label: String) {
        keyMap[label] = vk
    }

    /// Semua label yang tersedia.
    var labels: [String] {
        Array(keyMap.keys).sorted()
    }
}

let keymapManager = KeymapManager()
