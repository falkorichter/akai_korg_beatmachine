// Virtuelle MIDI-Quellen fuer Build und Test. Argumente: Quellennamen; mit ">" davor ein Ziel, dessen Empfang als "in <bytes>" ausgegeben wird. stdin: "<index> <byte> <byte> <byte>"
import CoreMIDI
import Foundation
var client = MIDIClientRef()
let status = MIDIClientCreate("beatmachine" as CFString, nil, nil, &client)
guard status == noErr else { fatalError("MIDIClientCreate \(status)") }
var sources: [MIDIEndpointRef] = []
for name in CommandLine.arguments.dropFirst() {
    if name.hasPrefix(">") {
        var d = MIDIEndpointRef()
        let status = MIDIDestinationCreateWithBlock(client, String(name.dropFirst()) as CFString, &d) { list, _ in
            for p in list.unsafeSequence() {
                let start = UnsafeRawPointer(p).advanced(by: MemoryLayout<MIDIPacket>.offset(of: \.data)!)
                let bytes = UnsafeRawBufferPointer(start: start, count: Int(p.pointee.length))
                print("in " + bytes.map { String($0) }.joined(separator: " ")); fflush(stdout)
            }
        }
        guard status == noErr else { fatalError("MIDIDestinationCreate \(name): \(status)") }
        continue
    }
    var s = MIDIEndpointRef()
    let status = MIDISourceCreate(client, name as CFString, &s)
    guard status == noErr else { fatalError("MIDISourceCreate \(name): \(status)") }
    sources.append(s)
}
print("ready"); fflush(stdout)
while let line = readLine() {
    let n = line.split(separator: " ").compactMap { Int($0) }
    guard n.count == 4 else { continue }
    let bytes = n[1...].map { UInt8($0) }
    var list = MIDIPacketList()
    let p = MIDIPacketListInit(&list)
    _ = MIDIPacketListAdd(&list, 1024, p, 0, bytes.count, bytes)
    MIDIReceived(sources[n[0]], &list)
}
