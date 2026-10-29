import os

import cv2


def extract_frames(video_path, num_frames=200):
    # 打开视频文件
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("无法打开视频文件")
        return

    # 获取视频的总帧数
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames < num_frames:
        print(f"视频总帧数 {total_frames} 少于需要抽取的帧数 {num_frames}，无法均匀抽取。")
        cap.release()
        return

    # 计算帧间隔
    frame_interval = total_frames // num_frames

    # 初始化计数器
    frame_count = 0
    saved_frame_count = 0
    base_path = r'D:\Heart_Cat\self'
    while cap.isOpened() and saved_frame_count < num_frames:
        ret, frame = cap.read()
        frame = cv2.resize(frame, (640, 360))
        if ret:
            if frame_count % frame_interval == 0:
                # 保存帧为图像文件
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                frame_filename = f"frame_{saved_frame_count:03d}.jpg"
                cv2.imwrite(os.path.join(base_path, frame_filename), frame)
                cv2.imshow("Frame", frame)
                cv2.waitKey(1)
                print(f"保存帧: {os.path.join(base_path, frame_filename)}")
                saved_frame_count += 1
            frame_count += 1
        else:
            break

    # 释放视频捕获对象
    cap.release()


if __name__ == "__main__":
    video_path = r"D:\Heart_Cat\学习类\比赛类\大创项目\树莓派\激光扫描建模仪\test2.mp4" # 替换为实际的视频文件路径
    extract_frames(video_path, 360)
