#include<tf2/LinearMath/Quaternion.h>
#include"rclcpp/rclcpp.hpp"
#include"tf2_ros/transform_broadcaster.h"
#include"tf2_ros/static_transform_broadcaster.h"
#include"geometry_msgs/msg/transform_stamped.hpp"
#include"nav_msgs/msg/odometry.hpp"

namespace tf_publisher
{

class TFpublisher : public rclcpp::Node
{
public:
    TFpublisher();
private:
    std::string odomtry_msg_;
    std::string lidar_frame_;

    std::shared_ptr<rclcpp::TimerBase> tf_timer_;
    std::shared_ptr<tf2_ros::StaticTransformBroadcaster> tf_lidar2gimbal_yaw_;
    std::shared_ptr<tf2_ros::StaticTransformBroadcaster> tf_lidar2odom_;
    geometry_msgs::msg::TransformStamped transform_lidar2gimbal_yaw_;
    geometry_msgs::msg::TransformStamped transform_lidar2odom_;
    tf2::Quaternion q_lidar2gimbal_yaw_;
    tf2::Quaternion q_lidar2odom_;
    rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom;

    void broadcaster_call_back(const nav_msgs::msg::Odometry::SharedPtr msg);
    void publish_tf();
};
}