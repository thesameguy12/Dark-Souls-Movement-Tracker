import os
import urllib.request

hand_model_path = './tasks/hand_landmarker.task'
pose_model_path = './tasks/pose_landmarker.task'
def get_models():
    if not os.path.exists(hand_model_path) or not os.path.exists(pose_model_path):
        print("Ensuring models are downloaded...")
        url_hand = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
        url_pose = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task"
        if not os.path.exists(hand_model_path): urllib.request.urlretrieve(url_hand, hand_model_path)
        if not os.path.exists(pose_model_path): urllib.request.urlretrieve(url_pose, pose_model_path)