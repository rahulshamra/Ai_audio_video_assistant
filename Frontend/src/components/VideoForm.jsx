import { useState } from "react";

function VideoForm({ onProcess, onProcessFile, loading }) {
  const [mode, setMode] = useState("youtube"); // "youtube" | "upload"
  const [url, setUrl] = useState("");
  const [file, setFile] = useState(null);
  const [language, setLanguage] = useState("english");

  const handleUrlSubmit = (e) => {
    e.preventDefault();
    if (!url.trim()) {
      alert("Please enter YouTube URL");
      return;
    }
    onProcess(url, language);
  };

  const handleFileSubmit = (e) => {
    e.preventDefault();
    if (!file) {
      alert("Please select an audio file");
      return;
    }
    onProcessFile(file, language);
  };

  return (
    <div className="panel">
      <h2>New transcript</h2>

      <div className="mode-toggle">
        <button
          type="button"
          className={mode === "youtube" ? "active" : ""}
          onClick={() => setMode("youtube")}
        >
          YouTube URL
        </button>
        <button
          type="button"
          className={mode === "upload" ? "active" : ""}
          onClick={() => setMode("upload")}
        >
          Upload audio
        </button>
      </div>

      {mode === "youtube" ? (
        <form onSubmit={handleUrlSubmit}>
          <div className="field">
            <label>YouTube URL</label>
            <input
              type="text"
              placeholder="https://youtube.com/watch?v=..."
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              disabled={loading}
            />
          </div>

          <div className="field">
            <label>Language</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              disabled={loading}
            >
              <option value="english">English</option>
              <option value="hindi">Hindi</option>
              <option value="hinglish">Hinglish</option>
            </select>
          </div>

          <button className="submit-btn" type="submit" disabled={loading}>
            {loading ? "Processing…" : "Process video"}
          </button>
        </form>
      ) : (
        <form onSubmit={handleFileSubmit}>
          <div className="field">
            <label>Audio file</label>
            <label className="file-drop">
              <input
                type="file"
                accept="audio/*"
                onChange={(e) => setFile(e.target.files[0])}
                disabled={loading}
              />
              <span>Click to choose a file</span>
              {file && <div className="file-name">{file.name}</div>}
            </label>
          </div>

          <div className="field">
            <label>Language</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              disabled={loading}
            >
              <option value="english">English</option>
              <option value="hindi">Hindi</option>
              <option value="hinglish">Hinglish</option>
            </select>
          </div>

          <button className="submit-btn" type="submit" disabled={loading}>
            {loading ? "Processing…" : "Upload & process"}
          </button>
        </form>
      )}
    </div>
  );
}

export default VideoForm;