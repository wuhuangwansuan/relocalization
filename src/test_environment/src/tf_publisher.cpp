#include"test_environment/tf_publisher.hpp"
#include"chrono"

namespace tf_publisher
{
    TFpublisher::TFpublisher():Node("tf_publisher")
    {
        this->declare_parameter<std::string>("odomtry_msg_", "Odometry");
        this->declare_parameter<std::string>("lidar_frame","lidar_frame");
        this->get_parameter("state_estimation_topic", odomtry_msg_);
        this->get_parameter("lidar_frame", lidar_frame_);

        tf_lidar2gimbal_yaw_ = std::make_shared<tf2_ros::StaticTransformBroadcaster>(this);
        tf_lidar2odom_ = std::make_shared<tf2_ros::StaticTransformBroadcaster>(this);
        tf_timer_ = this->create_wall_timer(std::chrono::milliseconds(100),std::bind(&TFpublisher::publish_tf,this));
        odom = this->create_subscription<nav_msgs::msg::Odometry>(
            odomtry_msg_, 5, std::bind(&TFpublisher::broadcaster_call_back, this, std::placeholders::_1));

    }

    void TFpublisher::broadcaster_call_back(const nav_msgs::msg::Odometry::SharedPtr msg)
    {
        try
        {
            RCLCPP_INFO(this->get_logger(),"odometry got at: %d",msg->header.stamp.sec);
            auto & pos = msg->pose.pose.position;
            double spatial_distence = sqrt(pow(pos.x,2)+pow(pos.y,2)+pow(pos.z,2));
            double planner_distence = sqrt(pow(pos.x,2)+pow(pos.y,2));
            RCLCPP_INFO(this->get_logger(),"<<----------------------------------------------------->>");
            RCLCPP_INFO(this->get_logger(),"coordinate system: %s||%s",msg->header.frame_id.c_str(),msg->child_frame_id.c_str());
            RCLCPP_INFO(this->get_logger(),"x:%f",pos.x);
            RCLCPP_INFO(this->get_logger(),"y:%f",pos.y);
            RCLCPP_INFO(this->get_logger(),"z:%F",pos.z);
            RCLCPP_INFO(this->get_logger(),"spatial_distence: %lf",spatial_distence);
            RCLCPP_INFO(this->get_logger(),"planner_distence: %lf",planner_distence);
        }
        catch(const std::exception& e)
        {
            RCLCPP_ERROR(this->get_logger(), "no Odomtry received: %s", e.what());
        }
    }

    void TFpublisher::publish_tf()
    {
        transform_lidar2gimbal_yaw_.header.stamp = this->get_clock()->now();
        transform_lidar2gimbal_yaw_.header.frame_id = "gimbal_yaw";
        transform_lidar2gimbal_yaw_.child_frame_id = "lidar_frame";
        transform_lidar2gimbal_yaw_.transform.translation.x = -0.1;
        transform_lidar2gimbal_yaw_.transform.translation.y = 0.0;
        transform_lidar2gimbal_yaw_.transform.translation.z = -0.14;
        q_lidar2gimbal_yaw_.setRPY(0.0, 0.0, 0.0);
        transform_lidar2gimbal_yaw_.transform.rotation.x = q_lidar2gimbal_yaw_.x();
        transform_lidar2gimbal_yaw_.transform.rotation.y = q_lidar2gimbal_yaw_.y();
        transform_lidar2gimbal_yaw_.transform.rotation.z = q_lidar2gimbal_yaw_.z();
        transform_lidar2gimbal_yaw_.transform.rotation.w = q_lidar2gimbal_yaw_.w();

        tf_lidar2gimbal_yaw_->sendTransform(transform_lidar2gimbal_yaw_);


        transform_lidar2odom_.header.stamp = this->get_clock()->now();
        transform_lidar2odom_.header.frame_id = "odom";
        transform_lidar2odom_.child_frame_id = "lidar_odom";
        transform_lidar2odom_.transform.translation.x = 0.0;
        transform_lidar2odom_.transform.translation.y = 0.0;
        transform_lidar2odom_.transform.translation.z = 0.0;
        q_lidar2odom_.setRPY(0.0, 0.0, 0.0);
        transform_lidar2odom_.transform.rotation.x = q_lidar2odom_.x();
        transform_lidar2odom_.transform.rotation.y = q_lidar2odom_.y();
        transform_lidar2odom_.transform.rotation.z = q_lidar2odom_.z();
        transform_lidar2odom_.transform.rotation.w = q_lidar2odom_.w(); 
        
        tf_lidar2odom_->sendTransform(transform_lidar2odom_);

        RCLCPP_INFO(this->get_logger(), "Publishing TF from %s to %s", 
        transform_lidar2gimbal_yaw_.header.frame_id.c_str(), transform_lidar2gimbal_yaw_.child_frame_id.c_str());
    }
}

int main(int argc,char *argv[])
{
    rclcpp::init(argc,argv);
    auto node = std::make_shared<tf_publisher::TFpublisher>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}