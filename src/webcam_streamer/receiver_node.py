import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

def main():
    Gst.init(None)

    # 수신 파이프라인
    pipeline_str = (
        "udpsrc port=5000 caps=\"application/x-rtp, media=(string)video, clock-rate=(int)90000, encoding-name=(string)H264, payload=(int)96\" ! "
        "rtpjitterbuffer latency=100 drop-on-latency=true ! "
        "rtph264depay ! h264parse ! avdec_h264 ! "
        "videoconvert ! "
        "queue max-size-buffers=1 ! "
        "autovideosink sync=false"
    )

    pipeline = Gst.parse_launch(pipeline_str)
    pipeline.set_state(Gst.State.PLAYING)

    print("수신 시작: 대기 중...")

    loop = GLib.MainLoop()
    try:
        loop.run()
    except KeyboardInterrupt:
        pass

    pipeline.set_state(Gst.State.NULL)

if __name__ == "__main__":
    main()