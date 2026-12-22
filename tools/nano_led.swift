// LED-Modus des nanoKONTROL2 lesen und setzen.
//   swift tools/nano_led.swift status
//   swift tools/nano_led.swift backup DATEI
//   swift tools/nano_led.swift external | internal     (sichert nichts, vorher backup)
//   swift tools/nano_led.swift restore DATEI
import CoreMIDI
import Foundation

func fail(_ text: String) -> Never { print("Fehler: " + text); exit(1) }
func name(_ e: MIDIEndpointRef) -> String {
    var s: Unmanaged<CFString>?
    MIDIObjectGetStringProperty(e, kMIDIPropertyDisplayName, &s)
    return s?.takeRetainedValue() as String? ?? ""
}
let lock = NSLock()
var received: [UInt8] = []
var client = MIDIClientRef(), input = MIDIPortRef(), output = MIDIPortRef()
MIDIClientCreate("nano_led" as CFString, nil, nil, &client)
MIDIInputPortCreateWithBlock(client, "in" as CFString, &input) { list, _ in
    for p in list.unsafeSequence() {
        let n = Int(p.pointee.length)
        let bytes = UnsafeRawPointer(p).advanced(by: MemoryLayout<MIDIPacket>.offset(of: \.data)!)
        lock.lock(); received += UnsafeRawBufferPointer(start: bytes, count: n); lock.unlock()
    }
}
MIDIOutputPortCreate(client, "out" as CFString, &output)
// Direkt nach dem Start ist die Geraeteliste gelegentlich noch leer
var found: (MIDIEndpointRef, MIDIEndpointRef)?
for _ in 0..<20 where found == nil {
    if let i = (0..<MIDIGetNumberOfSources()).map({ MIDIGetSource($0) }).first(where: { name($0).hasPrefix("nanoKONTROL2") }),
       let o = (0..<MIDIGetNumberOfDestinations()).map({ MIDIGetDestination($0) }).first(where: { name($0).hasPrefix("nanoKONTROL2") }) {
        found = (i, o)
    } else { RunLoop.current.run(until: Date().addingTimeInterval(0.1)) }
}
guard let (source, target) = found else { fail("nanoKONTROL2 nicht gefunden") }
MIDIPortConnectSource(input, source, nil)

let header: [UInt8] = [0xF0, 0x42, 0x40, 0x00, 0x01, 0x13, 0x00]
/// Sendet eine Nachricht und liefert die erste SysEx-Antwort, deren Funktionscode passt.
func request(_ body: [UInt8], expect: [[UInt8]]) -> [UInt8] {
    lock.lock(); received = []; lock.unlock()
    let message = header + body + [0xF7]
    let size = message.count + 64
    let buffer = UnsafeMutableRawPointer.allocate(byteCount: size, alignment: 8)
    let list = buffer.bindMemory(to: MIDIPacketList.self, capacity: 1)
    let first = MIDIPacketListInit(list)
    _ = MIDIPacketListAdd(list, size, first, 0, message.count, message)
    MIDISend(output, target, list)
    let end = Date().addingTimeInterval(3)
    while Date() < end {
        usleep(20000)
        lock.lock(); let data = received; lock.unlock()
        for part in data.split(separator: 0xF7) {
            guard let start = part.lastIndex(of: 0xF0) else { continue }
            let m = Array(part[start...])
            guard data.contains(0xF7), m.starts(with: header) else { continue }
            if expect.contains(where: { m.dropFirst(header.count).starts(with: $0) }) { return Array(m.dropFirst(header.count)) }
        }
    }
    fail("keine Antwort vom Geraet")
}
let dumpHead: [UInt8] = [0x7F, 0x7F, 0x02, 0x03, 0x05, 0x40]
func readScene() -> [UInt8] {
    let m = request([0x1F, 0x10, 0x00], expect: [dumpHead])
    guard m.count == 6 + 388 else { fail("unerwartete Laenge \(m.count)") }
    return m
}
func writeScene(_ scene: [UInt8]) {
    guard scene.count == 6 + 388, scene.starts(with: dumpHead), scene.allSatisfy({ $0 < 0x80 }) else { fail("ungueltige Einstellung") }
    let loaded = request(scene, expect: [[0x5F, 0x23], [0x5F, 0x24]])
    guard loaded[1] == 0x23 else { fail("Geraet lehnt die Daten ab") }
    let stored = request([0x1F, 0x11, 0x00], expect: [[0x5F, 0x21], [0x5F, 0x22]])
    guard stored[1] == 0x21 else { fail("Speichern im Geraet fehlgeschlagen") }
    guard readScene() == scene else { fail("Kontrolle: Geraet meldet andere Werte") }
}
// Nutzdaten sind 7-Bit-gepackt: [MSBs, Kanal, Steuermodus, LED-Modus, ...]
let modeIndex = 6 + 2, ledIndex = 6 + 3
func show(_ s: [UInt8]) { print("Steuermodus: \(s[modeIndex] == 0 ? "CC" : "DAW \(s[modeIndex])"), LED-Modus: \(s[ledIndex] == 0 ? "intern" : "extern")") }

let args = Array(CommandLine.arguments.dropFirst())
switch (args.first ?? "status", args.count) {
case ("status", _): show(readScene())
case ("backup", 2):
    if FileManager.default.fileExists(atPath: args[1]) { fail("\(args[1]) existiert schon") }
    let s = readScene(); show(s)
    try! (s.map { String(format: "%02X", $0) }.joined(separator: " ") + "\n").write(toFile: args[1], atomically: true, encoding: .utf8)
case ("external", 1), ("internal", 1):
    var s = readScene(); s[ledIndex] = args[0] == "external" ? 1 : 0
    writeScene(s); show(s)
case ("restore", 2):
    guard let text = try? String(contentsOfFile: args[1], encoding: .utf8) else { fail("Datei nicht lesbar") }
    let s = text.split(whereSeparator: { $0.isWhitespace }).compactMap { UInt8($0, radix: 16) }
    writeScene(s); show(s)
default: fail("status | backup DATEI | external | internal | restore DATEI")
}
