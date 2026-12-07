
import { useState, useRef, useEffect } from "react";
import "./App.css";

function App() {
  const [gesture, setGesture] = useState("Waiting...");
  const [confidence, setConfidence] = useState(0);
  const [cameraOn, setCameraOn] = useState(false);
  const [message, setMessage] = useState("");
  const [history, setHistory] = useState([]);

  const [statistics, setStatistics] = useState({
    fist: 0,
    open_palm: 0,
    pointing: 0,
    thumbs_up: 0,
    victory: 0,
  });

  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const busyRef = useRef(false);
  const lastPredictionRef = useRef("");

  const gestures = [
    { name: "Fist", icon: "✊", color: "#f97316" },
    { name: "Open Palm", icon: "🖐️", color: "#0ea5e9" },
    { name: "Pointing", icon: "👆", color: "#8b5cf6" },
    { name: "Thumbs Up", icon: "👍", color: "#22c55e" },
    { name: "Victory", icon: "✌️", color: "#ec4899" },
  ];

  async function startCamera() {
    try {
      setMessage("");

      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
      });

      streamRef.current = stream;
      setCameraOn(true);
      setGesture("Waiting...");
      setConfidence(0);
      lastPredictionRef.current = "";
    } catch (error) {
      setMessage("Camera access denied or unavailable.");
    }
  }

  function stopCamera() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }

    setCameraOn(false);
    setGesture("Waiting...");
    setConfidence(0);
    setMessage("");
  }

  useEffect(() => {
    if (!cameraOn || !videoRef.current) return;

    const video = videoRef.current;
    video.srcObject = streamRef.current;

    video.play().catch(console.error);

    const predictGesture = async () => {
      if (busyRef.current || video.readyState < 2) return;

      busyRef.current = true;

      try {
        const canvas = canvasRef.current;
        const context = canvas.getContext("2d");

        canvas.width = 64;
        canvas.height = 64;

        context.drawImage(video, 0, 0, 64, 64);

        const image = canvas.toDataURL("image/jpeg");

        const response = await fetch(
          "http://127.0.0.1:5000/predict",
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({ image }),
          }
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Prediction failed");
        }

        const detectedGesture = data.gesture.replaceAll("_", " ");
        const detectedConfidence = data.confidence;

        setGesture(detectedGesture);
        setConfidence(detectedConfidence);
        setMessage("");

        // Update gesture statistics
        setStatistics((previous) => ({
          ...previous,
          [data.gesture]: (previous[data.gesture] || 0) + 1,
        }));

        // Add new gesture to prediction history
        if (lastPredictionRef.current !== detectedGesture) {
          lastPredictionRef.current = detectedGesture;

          setHistory((previous) => [
            {
              gesture: detectedGesture,
              confidence: detectedConfidence,
              time: new Date().toLocaleTimeString(),
            },
            ...previous,
          ].slice(0, 5));
        }

      } catch (error) {
        setMessage("Prediction error: " + error.message);
      } finally {
        busyRef.current = false;
      }
    };

    const timer = setInterval(predictGesture, 700);

    return () => clearInterval(timer);
  }, [cameraOn]);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  const totalPredictions = Object.values(statistics).reduce(
    (sum, value) => sum + value,
    0
  );

  function clearHistory() {
    setHistory([]);
    lastPredictionRef.current = "";
  }

  function resetStatistics() {
    setStatistics({
      fist: 0,
      open_palm: 0,
      pointing: 0,
      thumbs_up: 0,
      victory: 0,
    });
  }

  return (
    <div className="app">

      {/* HEADER */}
      <header>
        <div className="header-icon">🤖</div>
        <h1>Hand Gesture Recognition</h1>
        <p>AI Powered Gesture Detection Using CNN</p>
        <span className="project-tag">Deep Learning Project</span>
      </header>

      {/* CAMERA STATUS */}
      <div className="status-banner">
        <span className={cameraOn ? "status-dot active" : "status-dot"}></span>
        <span>
          {cameraOn
            ? "Camera Connected – AI Recognition Active"
            : "Camera Offline – Click Start Camera"}
        </span>
      </div>

      {/* CAMERA AND RESULT */}
      <main className="dashboard">

        <section className="camera-card">
          <h2>📷 Live Camera</h2>

          <div className="camera-screen">
            {cameraOn ? (
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
              />
            ) : (
              <div className="camera-placeholder">
                <span>📸</span>
                <p>Your camera preview will appear here</p>
              </div>
            )}
          </div>

          <button
            className={cameraOn ? "stop-button" : "start-button"}
            onClick={cameraOn ? stopCamera : startCamera}
          >
            {cameraOn ? "⏹ Stop Camera" : "▶ Start Camera"}
          </button>

          {message && <p className="error-message">{message}</p>}
        </section>

        <section className="result-card">
          <h2>🎯 Recognition Result</h2>

          <div className="result-icon">🖐️</div>

          <h3>{gesture}</h3>

          <p className="confidence-label">
            Prediction Confidence
          </p>

          <div className="confidence-number">
            {confidence.toFixed(2)}%
          </div>

          <div className="progress">
            <div
              className="progress-fill"
              style={{ width: `${confidence}%` }}
            ></div>
          </div>

          <p className="result-info">
            {cameraOn
              ? "Analyzing your hand gesture..."
              : "Start camera to recognize gestures"}
          </p>
        </section>

      </main>

      {/* SUPPORTED GESTURES */}
      <section className="gesture-list">
        <h2>✨ Supported Hand Gestures</h2>

        <div className="gesture-grid">
          {gestures.map((item) => (
            <div
              className="gesture-item"
              key={item.name}
              style={{ borderTop: `5px solid ${item.color}` }}
            >
              <div className="gesture-icon">{item.icon}</div>
              <h3>{item.name}</h3>
            </div>
          ))}
        </div>
      </section>

      {/* GESTURE STATISTICS */}
      <section className="statistics-card">
        <div className="history-header">
          <h2>📈 Gesture Statistics</h2>

          <button
            className="clear-button"
            onClick={resetStatistics}
            disabled={totalPredictions === 0}
          >
            🔄 Reset Statistics
          </button>
        </div>

        <h3 className="total-count">
          Total Predictions: {totalPredictions}
        </h3>

        <div className="statistics-grid">
          {gestures.map((item) => {
            const key = item.name.toLowerCase().replaceAll(" ", "_");
            const count = statistics[key];

            const percentage = totalPredictions > 0
              ? (count / totalPredictions) * 100
              : 0;

            return (
              <div className="stat-item" key={item.name}>
                <div className="stat-heading">
                  <span>{item.icon} {item.name}</span>
                  <strong>{count}</strong>
                </div>

                <div className="stat-bar">
                  <div
                    className="stat-fill"
                    style={{
                      width: `${percentage}%`,
                      backgroundColor: item.color,
                    }}
                  ></div>
                </div>

                <p>{percentage.toFixed(1)}% of predictions</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* PREDICTION HISTORY */}
      <section className="history-card">

        <div className="history-header">
          <h2>📊 Prediction History</h2>

          <button
            className="clear-button"
            onClick={clearHistory}
            disabled={history.length === 0}
          >
            🗑️ Clear History
          </button>
        </div>

        {history.length === 0 ? (
          <p className="empty-history">
            No predictions yet. Start your camera!
          </p>
        ) : (
          <div className="history-list">
            {history.map((item, index) => (
              <div className="history-item" key={index}>
                <div>
                  <h3>{item.gesture}</h3>
                  <p>{item.time}</p>
                </div>

                <span className="history-confidence">
                  {Number(item.confidence).toFixed(2)}%
                </span>
              </div>
            ))}
          </div>
        )}

      </section>

      <canvas
        ref={canvasRef}
        style={{ display: "none" }}
      />

      {/* FOOTER */}
      <footer>
        <p>Hand Gesture Recognition | CNN Deep Learning Project</p>
        <p>Built with Python, TensorFlow, Flask and React</p>
      </footer>

    </div>
  );
}

export default App;
