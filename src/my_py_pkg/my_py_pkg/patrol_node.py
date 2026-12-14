import math
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped, Pose, Quaternion

# ===== 巡检点位表：(x, y, yaw)，在 map 坐标系下 =====
WAYPOINTS = [
    (-0.3906, -0.1975,  0.0123),
    ( 0.4827,  2.3032,  0.2049),
    ( 1.9964,  1.2597, -0.1711),
    ( 3.3180,  0.1350, -0.0311),
]

HOLD_TIME = 5.0   # 每个点到达后停留秒数（预留拍照/检测接口）
LOOP = True       # True=走完一圈循环；False=走一轮就停


def yaw_to_quaternion(yaw: float) -> Quaternion:
    q = Quaternion()
    q.z = math.sin(yaw / 2.0)
    q.w = math.cos(yaw / 2.0)
    return q


class PatrolNode(Node):
    def __init__(self):
        super().__init__('patrol_node')
        self.client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.get_logger().info('等待 Nav2 动作服务器...')
        self.client.wait_for_server()
        self.get_logger().info('Nav2 已连接，开始巡检')

    def send_goal(self, x: float, y: float, yaw: float) -> bool:
        goal = NavigateToPose.Goal()
        pose = Pose()
        pose.position.x = x
        pose.position.y = y
        pose.orientation = yaw_to_quaternion(yaw)

        goal.pose = PoseStamped()
        goal.pose.header.frame_id = 'map'
        goal.pose.pose = pose

        self.get_logger().info(f'导航前往: x={x:.2f}, y={y:.2f}')
        send_future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)
        goal_handle = send_future.result()

        if not goal_handle.accepted:
            self.get_logger().warn('目标点被 Nav2 拒绝')
            return False

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        status = result_future.result().status

        # action 状态：4=SUCCEEDED, 5=ABORTED, 6=CANCELED
        if status == 4:
            self.get_logger().info('已到达点位')
            return True
        else:
            self.get_logger().warn(f'未成功到达, 状态码={status}')
            return False

    def run(self):
        while rclpy.ok():
            for i, (x, y, yaw) in enumerate(WAYPOINTS):
                self.get_logger().info(f'===== 第 {i + 1}/{len(WAYPOINTS)} 个巡检点 =====')
                ok = self.send_goal(x, y, yaw)
                if ok:
                    self.get_logger().info(f'停留 {HOLD_TIME}s ...')
                    time.sleep(HOLD_TIME)
                else:
                    self.get_logger().warn('该点未到达，继续下一个点')

            if not LOOP:
                break
            self.get_logger().info('一轮巡检完成，开始下一轮')

        self.get_logger().info('巡检结束')


def main(args=None):
    rclpy.init(args=args)
    node = PatrolNode()
    try:
        node.run()
    except KeyboardInterrupt:
        node.get_logger().info('收到中断，停止巡检')
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
