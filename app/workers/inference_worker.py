import os
import cv2

from app.services import job_service
from app.models.result import JobResult, Detection
from app.services.job_service import storage
from app.services.inference_service import YoloInferenceService

MODEL_PATH = os.getenv("MODEL_PATH", "spitting_detection_model.pt")
inference_service = YoloInferenceService(MODEL_PATH)

def process_job(job_id: str):
    job_service.mark_job_processing(job_id)

    job = job_service.get_job(job_id)
    video_path = storage.get_access_url(job.video_key)

    detections = inference_service.run(video_path)

    result_detections = []

    for idx, (timestamp, conf, frame) in enumerate(detections, start=1):
        success, buffer = cv2.imencode(".jpg", frame)
        if not success:
            continue

        frame_key = storage.upload_frame(
            buffer.tobytes(),
            filename = f"{job_id}_frame-{idx}.jpg"
        )

        result_detections.append(
            Detection(
                timestamp = timestamp,
                confidence = conf,
                frame_key = frame_key
            )
        )

    result = JobResult(job_id = job_id, detections = result_detections)
    job_service.save_job_result(result)
    job_service.mark_job_completed(job_id)