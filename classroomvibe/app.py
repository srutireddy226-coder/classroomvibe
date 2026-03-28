import streamlit as st
import cv2
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from emotion_engine import (analyze_classroom,
                            get_classroom_summary,
                            get_teaching_suggestion)
from PIL import Image

st.set_page_config(
    page_title="ClassRoom Vibe AI",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.vibe-box {
    background: #1a1a2e;
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    border: 2px solid #4ECDC4;
    margin: 5px;
}
.suggestion-box {
    background: #0d2137;
    border-radius: 15px;
    padding: 25px;
    border: 2px solid #FF6B6B;
    text-align: center;
    font-size: 1.3em;
}
.student-box {
    background: #1a1a2e;
    border-radius: 10px;
    padding: 15px;
    text-align: center;
    margin: 5px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style='text-align:center; color:#4ECDC4'>
    🎓 ClassRoom Vibe AI
</h1>
<p style='text-align:center; color:#aaa; font-size:1.2em'>
    Real-Time Classroom Emotion Intelligence
</p>
""", unsafe_allow_html=True)

st.markdown("---")

EMOJI = {
    'HAPPY': '😊', 'SAD': '😢',
    'ANGRY': '😡', 'FEAR': '😰',
    'SURPRISE': '😮', 'NEUTRAL': '😐',
    'DISGUST': '🤢', 'CONFUSED': '😕'
}

COLORS = {
    'HAPPY': '#00ff88', 'SAD': '#4ECDC4',
    'ANGRY': '#FF6B6B', 'FEAR': '#FFEAA7',
    'SURPRISE': '#A29BFE', 'NEUTRAL': '#DFE6E9',
    'CONFUSED': '#FD79A8', 'DISGUST': '#6C5CE7'
}

def draw_faces(frame, students):
    for s in students:
        r = s['region']
        x, y, w, h = r['x'], r['y'], r['w'], r['h']
        emotion = s['emotion']
        emoji = EMOJI.get(emotion, '😐')
        color = (0, 255, 136)
        cv2.rectangle(frame, (x,y), (x+w, y+h), color, 2)
        label = f"{emotion}"
        cv2.putText(frame, label, (x, y-10),
                   cv2.FONT_HERSHEY_SIMPLEX,
                   0.7, color, 2)
    return frame

def show_dashboard(students, summary):
    st.markdown("---")
    st.markdown("## 📊 Live Classroom Dashboard")
    total = len(students)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class='vibe-box'>
            <h1 style='color:#4ECDC4; font-size:3em'>
                {total}
            </h1>
            <h3>Students Detected</h3>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        if summary:
            dominant = max(summary, key=summary.get)
            emoji = EMOJI.get(dominant, '😐')
            st.markdown(f"""
            <div class='vibe-box'>
                <h1 style='font-size:3em'>{emoji}</h1>
                <h3>Dominant Mood</h3>
                <h4 style='color:#FF6B6B'>{dominant}</h4>
            </div>
            """, unsafe_allow_html=True)

    with col3:
        if summary:
            engaged = round(
                summary.get('HAPPY', 0) +
                summary.get('SURPRISE', 0), 1)
            color = "#00ff88" if engaged > 50 else "#FF6B6B"
            st.markdown(f"""
            <div class='vibe-box'>
                <h1 style='color:{color}; font-size:3em'>
                    {engaged}%
                </h1>
                <h3>Engagement Rate</h3>
            </div>
            """, unsafe_allow_html=True)

    if students:
        st.markdown("### 👥 Individual Student Analysis")
        cols = st.columns(min(len(students), 4))
        for i, s in enumerate(students[:4]):
            with cols[i]:
                emoji = EMOJI.get(s['emotion'], '😐')
                st.markdown(f"""
                <div class='student-box'>
                    <h2>{emoji}</h2>
                    <h4>Student {s['id']}</h4>
                    <p style='color:#4ECDC4'>
                        {s['emotion']}
                    </p>
                </div>
                """, unsafe_allow_html=True)

    if summary:
        st.markdown("### 📈 Emotion Breakdown")
        fig = go.Figure(go.Bar(
            x=[f"{EMOJI.get(e,'😐')} {e}"
               for e in summary.keys()],
            y=list(summary.values()),
            marker_color=[COLORS.get(e, '#4ECDC4')
                         for e in summary.keys()],
            text=[f"{v}%" for v in summary.values()],
            textposition='auto'
        ))
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            yaxis_title="Percentage %",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

    suggestion = get_teaching_suggestion(summary)
    st.markdown(f"""
    <div class='suggestion-box'>
        <h3 style='color:#FF6B6B'>
            🎯 AI Teaching Suggestion
        </h3>
        <h2>{suggestion}</h2>
    </div>
    """, unsafe_allow_html=True)

mode = st.radio(
    "Choose Mode:",
    ["📸 Upload Class Photo", "🎥 Live Camera"],
    horizontal=True
)

if mode == "📸 Upload Class Photo":
    uploaded = st.file_uploader(
        "Upload classroom photo",
        type=['jpg','jpeg','png']
    )
    if uploaded:
        image = Image.open(uploaded)
        frame = np.array(image)
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption="Uploaded Photo",
                    use_column_width=True)

        if st.button("🔍 Analyze Classroom Emotions!",
                      use_container_width=True):
            with st.spinner("🤖 Reading emotions..."):
                students = analyze_classroom(frame_bgr)
                summary = get_classroom_summary(students)
                annotated = draw_faces(
                    frame_bgr.copy(), students)
                annotated_rgb = cv2.cvtColor(
                    annotated, cv2.COLOR_BGR2RGB)

            with col2:
                st.image(annotated_rgb,
                        caption="AI Detection",
                        use_column_width=True)
            show_dashboard(students, summary)

elif mode == "🎥 Live Camera":
    st.info("📸 Click capture to analyze live!")
    img_file = st.camera_input(
        "Point camera at the classroom!"
    )
    if img_file:
        image = Image.open(img_file)
        frame = np.array(image)
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        with st.spinner("🤖 Scanning all faces..."):
            students = analyze_classroom(frame_bgr)
            summary = get_classroom_summary(students)
            annotated = draw_faces(
                frame_bgr.copy(), students)
            annotated_rgb = cv2.cvtColor(
                annotated, cv2.COLOR_BGR2RGB)

        col1, col2 = st.columns(2)
        with col1:
            st.image(frame, caption="Original",
                    use_column_width=True)
        with col2:
            st.image(annotated_rgb,
                    caption="AI Detection",
                    use_column_width=True)
        show_dashboard(students, summary)

st.markdown("---")
st.markdown("""
<p style='text-align:center; color:#555'>
    🎓 ClassRoom Vibe AI —
    Built for AI & Innovation Sprints 2026 🏆
</p>
""", unsafe_allow_html=True)