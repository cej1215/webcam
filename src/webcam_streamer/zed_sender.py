import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import gi
from rclpy.qos import qos_profile_sensor_data

gi.require_version('Gst', '1.0')
from gi.repository import Gst

class ZedSender(Node):
    def __init__(self):
        super().__init__('zed_sender_node')
        Gst.init(None)
        self.bridge = CvBridge()

        self.zed_w = 640
        self.zed_h = 480
        self.zed_fps = 30

        gst_str = (
            "appsrc name=src is-live=true format=time do-timestamp=true block=false ! "
            f"video/x-raw,format=BGR,width={self.zed_w},height={self.zed_h},framerate={self.zed_fps}/1 ! "
            "videoconvert ! video/x-raw,format=I420 ! "
            "queue max-size-buffers=1 leaky=downstream ! "
            "x264enc tune=zerolatency bitrate=1500 speed-preset=ultrafast key-int-max=30 ! h264parse ! "
            "rtph264pay config-interval=1 pt=96 ! udpsink host=127.0.0.1 port=5001 sync=false async=false"
        )

        self.pipeline = Gst.parse_launch(gst_str)
        self.src = self.pipeline.get_by_name('src')
        ret = self.pipeline.set_state(Gst.State.PLAYING)
        self.get_logger().info(f'ZED 송신 시작(5001), set_state={ret}')

        self.create_subscription(Image, '/zed/zed_node/left/image_rect_color', self.zed_cb,
    qos_profile_sensor_data)

        self.frame_idx = 0
        self.frame_duration = Gst.util_uint64_scale_int(1, Gst.SECOND, self.zed_fps)

    def cb(self, msg: Image):
        cv_img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        if (cv_img.shape[1], cv_img.shape[0]) != (self.zed_w, self.zed_h):
            cv_img = cv2.resize(cv_img, (self.zed_w, self.zed_h))

        data = cv_img.tobytes()
        buf = Gst.Buffer.new_allocate(None, len(data), None)

        buf.fill(0, data)
        pts = self._frame_idx * self._frame_duration
        buf.pts = pts
        buf.dts = pts
        buf.duration = self._frame_duration
        self._frame_idx += 1

        ret = self.zed_src.emit("push-buffer", buf)

    def destroy_node(self):
        try:
            self.pipeline.set_state(Gst.State.NULL)
        except Exception:
            pass
        super().destroy_node()

def main():
    rclpy.init()
    node = ZedSender()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
