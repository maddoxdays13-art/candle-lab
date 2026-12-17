// usage: encode <framesDir> <fps> <audio.wav|-> <out.mp4>   (f_00000.jpg ... -> H.264 + AAC mp4, no ffmpeg needed)
import AVFoundation
import CoreGraphics
import ImageIO
import Foundation

let a = CommandLine.arguments
guard a.count >= 5 else { print("usage: encode <framesDir> <fps> <audio.wav|-> <out.mp4>"); exit(1) }
let dir = a[1], fps = Int32(a[2])!, audioPath = a[3], outPath = a[4]
let files = try FileManager.default.contentsOfDirectory(atPath: dir).filter { $0.hasPrefix("f_") && $0.hasSuffix(".jpg") }.sorted()
guard let first = files.first, let src0 = CGImageSourceCreateWithURL(URL(fileURLWithPath: dir + "/" + first) as CFURL, nil), let im0 = CGImageSourceCreateImageAtIndex(src0, 0, nil) else { print("no frames"); exit(1) }
let W = im0.width, H = im0.height
try? FileManager.default.removeItem(atPath: outPath)
let writer = try AVAssetWriter(outputURL: URL(fileURLWithPath: outPath), fileType: .mp4)
let vin = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 6_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel, AVVideoMaxKeyFrameIntervalKey: Int(fps)]])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: vin, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
writer.add(vin)
var ain: AVAssetWriterInput? = nil, reader: AVAssetReader? = nil, rout: AVAssetReaderTrackOutput? = nil
if audioPath != "-" {
  let asset = AVURLAsset(url: URL(fileURLWithPath: audioPath)); let tr = asset.tracks(withMediaType: .audio)[0]
  reader = try AVAssetReader(asset: asset); rout = AVAssetReaderTrackOutput(track: tr, outputSettings: [AVFormatIDKey: kAudioFormatLinearPCM, AVLinearPCMBitDepthKey: 16, AVLinearPCMIsFloatKey: false, AVLinearPCMIsBigEndianKey: false, AVLinearPCMIsNonInterleaved: false, AVSampleRateKey: 44100, AVNumberOfChannelsKey: 2])
  reader!.add(rout!)
  ain = AVAssetWriterInput(mediaType: .audio, outputSettings: [AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: 44100, AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 160_000]); writer.add(ain!)
  reader!.startReading()
}
writer.startWriting(); writer.startSession(atSourceTime: .zero)
var audioDone = (ain == nil)
func pumpAudio(upTo t: Double) {
  guard let ain = ain, let rout = rout, !audioDone else { return }
  while ain.isReadyForMoreMediaData {
    guard let sb = rout.copyNextSampleBuffer() else { ain.markAsFinished(); audioDone = true; return }
    ain.append(sb); if CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(sb)) > t + 0.5 { return }
  }
}
let cs = CGColorSpaceCreateDeviceRGB()
for (i, f) in files.enumerated() {
  while !vin.isReadyForMoreMediaData { pumpAudio(upTo: Double(i) / Double(fps)); usleep(2000) }
  guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: dir + "/" + f) as CFURL, nil), let im = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
  var pb: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pb)
  CVPixelBufferLockBaseAddress(pb!, [])
  let ctx = CGContext(data: CVPixelBufferGetBaseAddress(pb!), width: W, height: H, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(pb!), space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
  ctx.draw(im, in: CGRect(x: 0, y: 0, width: W, height: H)); CVPixelBufferUnlockBaseAddress(pb!, [])
  adaptor.append(pb!, withPresentationTime: CMTime(value: CMTimeValue(i), timescale: fps)); pumpAudio(upTo: Double(i) / Double(fps))
}
vin.markAsFinished()
while !audioDone { pumpAudio(upTo: 1e9); usleep(2000) }
let sem = DispatchSemaphore(value: 0); writer.finishWriting { sem.signal() }; sem.wait()
print(writer.status == .completed ? "wrote \(outPath) (\(files.count) frames)" : "FAILED \(String(describing: writer.error))")
