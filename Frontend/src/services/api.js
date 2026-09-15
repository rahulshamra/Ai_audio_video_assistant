const API_URL = "http://127.0.0.1:8000";


// ==========================================
// Process YouTube Video
// ==========================================

export const processVideo = async (
  url,
  language
) => {

  const response = await fetch(
    `${API_URL}/process`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        url: url,
        language: language,
      }),
    }
  );


  const data = await response.json();


  if (!response.ok) {

    throw new Error(
      data.detail ||
      "Video processing failed"
    );

  }


  return data;
};


// ==========================================
// Process Uploaded Audio File
// ==========================================

export const processAudioFile = async (
  file,
  language
) => {

  const formData = new FormData();


  // Add file
  formData.append(
    "file",
    file
  );


  // Add language
  formData.append(
    "language",
    language
  );


  const response = await fetch(
    `${API_URL}/process-file`,
    {
      method: "POST",

      body: formData,
    }
  );


  const data = await response.json();


  if (!response.ok) {

    throw new Error(
      data.detail ||
      "Audio processing failed"
    );

  }


  return data;
};


// ==========================================
// Ask Question
// ==========================================

export const askQuestion = async (
  question
) => {

  const response = await fetch(
    `${API_URL}/ask`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        question: question,
      }),
    }
  );


  const data = await response.json();


  if (!response.ok) {

    throw new Error(
      data.detail ||
      "Failed to get answer"
    );

  }


  return data;
};