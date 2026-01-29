import sys
import gi

gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib

def main():
    Gst.init(None)

    pipeline_str = (
        "v4l2src device=/dev/video4 io-mode=mmap do-timestamp=true ! "
        "image/jpeg,width=640,height=480,framerate=30/1 ! jpegdec ! videoconvert ! "
        "videorate ! video/x-raw,framerate=30/1 ! "
        "queue max-size-buffers=2 leaky=downstream ! comp.sink_0 "

        "v4l2src device=/dev/video6 io-mode=mmap do-timestamp=true ! "
        "image/jpeg,width=640,height=480,framerate=30/1 ! jpegdec ! videoconvert ! "
        "videorate ! video/x-raw,framerate=30/1 ! "
        "queue max-size-buffers=2 leaky=downstream ! comp.sink_1 "

        "compositor name=comp sink_0::xpos=0 sink_1::xpos=640 ! videoconvert ! "
        "x264enc tune=zerolatency bitrate=2500 speed-preset=ultrafast key-int-max=30 ! h264parse ! "
        "rtph264pay config-interval=1 pt=96 ! udpsink host=192.168.0.27 port=5000 sync=false async=false"

    )

    pipeline = Gst.parse_launch(pipeline_str)
    pipeline.set_state(Gst.State.PLAYING)

    print("송신 시작: 전송 중...")

    loop = GLib.MainLoop()
    try:
        loop.run()
    except KeyboardInterrupt:
        pass

    pipeline.set_state(Gst.State.NULL)

if __name__ == "__main__":
    main()