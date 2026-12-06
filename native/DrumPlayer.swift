import Foundation
import AVFoundation
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let files = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil).filter {$0.pathExtension == "wav"}.sorted {$0.lastPathComponent < $1.lastPathComponent}
var players: [[AVAudioPlayer]] = []
for file in files {
    var voices: [AVAudioPlayer] = []
    for _ in 0..<4 {
        let p = try AVAudioPlayer(contentsOf: file)
        p.prepareToPlay()
        voices.append(p)
    }
    players.append(voices)
}
var next = Array(repeating: 0, count: players.count)
print("READY")
fflush(stdout)
while let line = readLine() {
    let fields = line.split(separator: " ").compactMap { Int($0) }
    if fields.count != 2 { continue }
    let index = fields[0], velocity = fields[1]
    if index < 0 || index >= players.count { continue }
    let p = players[index][next[index]]
    next[index] = (next[index] + 1) % players[index].count
    p.stop()
    p.currentTime = 0
    p.volume = Float(max(0, min(127, velocity))) / 127.0 * 0.65
    p.play()
}
for group in players { for p in group { p.stop() } }
