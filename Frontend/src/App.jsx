import { useState } from "react";
import VideoForm from "./components/VideoForm";
import Result from "./components/Result";
import Chat from "./components/Chat";
import { processVideo, processAudioFile } from "./services/api";
import "./App.css";

function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleProcess = async (url, language) => {
    try {
      setLoading(true);
      setError("");
      setResult(null);
      const data = await processVideo(url, language);
      setResult(data);
    } catch (error) {
      console.error(error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleProcessFile = async (file, language) => {
    try {
      setLoading(true);
      setError("");
      setResult(null);
      const data = await processAudioFile(file, language);
      setResult(data);
    } catch (error) {
      console.error(error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header__content">
          <div className="brand-mark">
            <span /><span /><span /><span /><span /><span />
          </div>
          <div className="header-copy">
            <h1>AI Video Assistant</h1>
            <p>Summarize YouTube videos or audio files and ask questions using AI.</p>
          </div>
        </div>
      </header>

      <main className="app-main">
        {/* Form: centered, top of the page */}
        <div className="form-wrapper">
          <VideoForm
            onProcess={handleProcess}
            onProcessFile={handleProcessFile}
            loading={loading}
          />
        </div>

        {error && <div className="banner-error">{error}</div>}

        {/* Result: left column, Chat: right column */}
        {result && (
          <div className="results-workspace">
            <div className="panel result-col">
              <Result result={result} />
            </div>
            <div className="panel chat-col">
              <Chat />
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;