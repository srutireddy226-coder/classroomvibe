from deepface import DeepFace
import cv2
import numpy as np

def analyze_classroom(frame):
    try:
        results = DeepFace.analyze(
            frame,
            actions=['emotion'],
            enforce_detection=False,
            detector_backend='opencv'
        )
        if isinstance(results, dict):
            results = [results]
        students = []
        for i, face in enumerate(results):
            emotion = face['dominant_emotion']
            emotions = face['emotion']
            region = face['region']
            students.append({
                'id': i + 1,
                'emotion': emotion.upper(),
                'scores': emotions,
                'region': region
            })
        return students
    except Exception as e:
        return []

def get_classroom_summary(students):
    if not students:
        return {}
    emotion_counts = {}
    for s in students:
        e = s['emotion']
        emotion_counts[e] = emotion_counts.get(e, 0) + 1
    total = len(students)
    summary = {
        emotion: round((count/total)*100, 1)
        for emotion, count in emotion_counts.items()
    }
    return summary

def get_teaching_suggestion(summary):
    if not summary:
        return "📷 No faces detected — adjust camera!"
    dominant = max(summary, key=summary.get)
    percentage = summary[dominant]
    suggestions = {
        'CONFUSED': f"😕 {percentage}% students confused! → Slow down & re-explain!",
        'SAD': f"😢 {percentage}% students sad! → Take a break & motivate!",
        'ANGRY': f"😡 {percentage}% students frustrated! → Change approach!",
        'FEAR': f"😰 {percentage}% students anxious! → Reduce pressure!",
        'HAPPY': f"😊 {percentage}% students happy! → Great! Keep going!",
        'SURPRISE': f"😮 {percentage}% students surprised! → They are curious!",
        'NEUTRAL': f"😐 {percentage}% students neutral! → Add interaction!",
        'DISGUST': f"🤢 {percentage}% disengaged! → Switch activity!"
    }
    return suggestions.get(dominant, "✅ Class is engaged!")