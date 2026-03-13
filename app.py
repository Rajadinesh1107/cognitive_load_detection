from flask import Flask, render_template, jsonify, request
import cv2
import numpy as np
import sounddevice as sd
import csv
from datetime import datetime
import os

app = Flask(__name__)

# face detector
face = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

CSV_FILE="stress_data.csv"

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE,"w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["timestamp","score","status"])


def get_video_score():

    cap=cv2.VideoCapture(0)
    ret,frame=cap.read()

    score=0

    if ret:

        gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)

        faces=face.detectMultiScale(gray,1.3,5)

        if len(faces)>0:
            score=np.random.randint(40,90)
        else:
            score=np.random.randint(1,20)

    cap.release()

    return int(score)


def get_audio_score():

    duration=1

    recording=sd.rec(int(duration*16000),
                     samplerate=16000,
                     channels=1)

    sd.wait()

    volume=np.linalg.norm(recording)*10

    score=min(int(volume),100)

    return score


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/realtime_scores")
def realtime_scores():

    video=get_video_score()
    audio=get_audio_score()

    return jsonify({
        "video":video,
        "audio":audio
    })


@app.route("/save_stress",methods=["POST"])
def save_stress():

    data=request.json
    score=data["score"]

    status="Normal"

    if score>50:
        status="High Stress"

    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(CSV_FILE,"a",newline="") as f:
        writer=csv.writer(f)
        writer.writerow([timestamp,score,status])

    return jsonify({"saved":True})


@app.route("/get_records")
def get_records():

    rows=[]

    with open(CSV_FILE,"r") as f:

        next(f)

        for line in f.readlines()[-10:]:

            timestamp,score,status=line.strip().split(",")

            rows.append({
                "timestamp":timestamp,
                "score":score,
                "status":status
            })

    rows.reverse()

    return jsonify(rows)


if __name__=="__main__":
    app.run(debug=True)