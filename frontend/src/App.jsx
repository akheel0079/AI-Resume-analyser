// src/App.jsx - Human-Centric Beautiful UI
import React, { useState, useCallback } from 'react';
import './styles/App.css';

function App() {
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [activeTab, setActiveTab] = useState('match');
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [fileName, setFileName] = useState('');

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    const file = e.dataTransfer.files[0];
    if (file && file.type === 'application/pdf') {
      setResumeFile(file);
      setFileName(file.name);
      setError(null);
    } else {
      setError('Please upload a valid PDF file');
    }
  }, []);

  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (file && file.type === 'application/pdf') {
      setResumeFile(file);
      setFileName(file.name);
      setError(null);
    } else {
      setError('Please upload a valid PDF file');
    }
  };

  const handleAnalyze = async () => {
    if (!resumeFile) {
      setError('Please upload a resume first');
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('file', resumeFile);
      
      const response = await fetch('http://localhost:8000/upload?include_context=true&strict_mode=true', {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `HTTP ${response.status}`);
      }
      
      const data = await response.json();
      
      setResults({
        type: 'analyze',
        resume_skills: data.skills || [],
        text_preview: data.text_preview,
        text_length: data.text_length,
        filename: data.filename,
        skills_by_category: data.skills_by_category,
        summary: data.summary,
        timestamp: data.timestamp
      });
      
    } catch (error) {
      setError(`Analysis failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleMatch = async () => {
    if (!resumeFile) {
      setError('Please upload a resume first');
      return;
    }
    if (!jobDescription.trim()) {
      setError('Please enter a job description');
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('file', resumeFile);
      formData.append('job_description', jobDescription);
      
      const response = await fetch('http://localhost:8000/match?strict_mode=true', {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `HTTP ${response.status}`);
      }
      
      const data = await response.json();
      
      setResults({
        type: 'match',
        ...data
      });
      
    } catch (error) {
      setError(`Match failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResumeFile(null);
    setFileName('');
    setJobDescription('');
    setResults(null);
    setError(null);
    const fileInput = document.getElementById('resume-upload');
    if (fileInput) fileInput.value = '';
  };

  const getScoreColor = (score) => {
    if (score >= 70) return '#10b981';
    if (score >= 50) return '#f59e0b';
    return '#ef4444';
  };

  const getScoreEmoji = (score) => {
    if (score >= 70) return '🌟';
    if (score >= 50) return '💪';
    return '📈';
  };

  return (
    <div className="app" onDragEnter={handleDrag}>
      {/* Animated Background */}
      <div className="bg-animation">
        <div className="circle circle-1"></div>
        <div className="circle circle-2"></div>
        <div className="circle circle-3"></div>
      </div>

      {/* Header */}
      <header className="header glass-effect">
        <div className="header-content">
          <div className="logo">
            <div className="logo-icon-wrapper">
              <span className="logo-icon">✨</span>
            </div>
            <div>
              <h1>AI Resume Analyzer</h1>
              <p className="tagline">Smart matching for your career journey</p>
            </div>
          </div>
          <div className="header-status">
            <span className="status-dot"></span>
            <span className="status-text">Ready</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="main">
        <div className="container">
          {/* Upload Card */}
          <div className={`upload-card glass-effect ${dragActive ? 'drag-active' : ''}`}
               onDragEnter={handleDrag}
               onDragLeave={handleDrag}
               onDragOver={handleDrag}
               onDrop={handleDrop}>
            <div className="upload-area">
              {!resumeFile ? (
                <>
                  <div className="upload-icon-wrapper">
                    <div className="upload-icon">📄</div>
                  </div>
                  <h3>Drop your resume here</h3>
                  <p>or click to browse files</p>
                  <input
                    id="resume-upload"
                    type="file"
                    accept=".pdf"
                    onChange={handleFileUpload}
                    style={{ display: 'none' }}
                  />
                  <button className="btn-upload" onClick={() => document.getElementById('resume-upload').click()}>
                    <span>📁</span> Choose PDF
                  </button>
                  <div className="upload-hint">
                    <span>📌</span> Supports PDF files up to 10MB
                  </div>
                </>
              ) : (
                <div className="file-info">
                  <div className="file-icon-wrapper">
                    <span className="file-icon">📄</span>
                  </div>
                  <div className="file-details">
                    <strong>{fileName}</strong>
                    <span>{(resumeFile.size / 1024).toFixed(2)} KB</span>
                  </div>
                  <button className="btn-remove" onClick={handleReset}>
                    <span>✕</span>
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Tabs */}
          <div className="tabs glass-effect">
            <button
              className={`tab ${activeTab === 'match' ? 'active' : ''}`}
              onClick={() => setActiveTab('match')}
            >
              <span className="tab-icon">🎯</span>
              Match with Job
              <span className="tab-badge">AI</span>
            </button>
            <button
              className={`tab ${activeTab === 'analyze' ? 'active' : ''}`}
              onClick={() => setActiveTab('analyze')}
            >
              <span className="tab-icon">📊</span>
              Analyze Resume
              <span className="tab-badge">Scan</span>
            </button>
          </div>

          {/* Job Description Card */}
          {activeTab === 'match' && (
            <div className="card glass-effect">
              <div className="card-header">
                <div className="card-icon-wrapper">
                  <span className="card-icon">💼</span>
                </div>
                <div>
                  <h3>Job Description</h3>
                  <p className="card-subtitle">Paste the job posting you want to match against</p>
                </div>
              </div>
              <textarea
                className="job-description"
                placeholder="Paste the job description here..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                rows={6}
              />
              <div className="char-count">
                <span>📝</span> {jobDescription.length} characters
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="action-buttons">
            {activeTab === 'match' ? (
              <button
                className="btn-primary btn-match"
                onClick={handleMatch}
                disabled={loading || !resumeFile}
              >
                {loading ? (
                  <>
                    <span className="spinner"></span>
                    Analyzing...
                  </>
                ) : (
                  <>
                    <span>🔍</span>
                    Find Match
                    <span className="btn-shine"></span>
                  </>
                )}
              </button>
            ) : (
              <button
                className="btn-primary btn-analyze"
                onClick={handleAnalyze}
                disabled={loading || !resumeFile}
              >
                {loading ? (
                  <>
                    <span className="spinner"></span>
                    Analyzing...
                  </>
                ) : (
                  <>
                    <span>📊</span>
                    Analyze Resume
                    <span className="btn-shine"></span>
                  </>
                )}
              </button>
            )}
            <button className="btn-secondary" onClick={handleReset} disabled={loading}>
              <span>🔄</span>
              Reset
            </button>
          </div>

          {/* Error Message */}
          {error && (
            <div className="error-message">
              <span>⚠️</span>
              <p>{error}</p>
              <button className="error-close" onClick={() => setError(null)}>✕</button>
            </div>
          )}

          {/* Results */}
          {results && !loading && (
            <div className="results slide-up">
              {/* Match Mode Results */}
              {results.type === 'match' && (
                <>
                  {/* Score Card */}
                  {results.match_score && (
                    <div className="score-card">
                      <div className="score-header">
                        <div>
                          <h3>Overall Match Score</h3>
                          <p className="score-subtitle">
                            {getScoreEmoji(results.match_score)} Based on skills and experience
                          </p>
                        </div>
                        <div className="score-value" style={{ color: getScoreColor(results.match_score) }}>
                          {results.match_score}%
                        </div>
                      </div>
                      <div className="score-details">
                        {results.semantic_score && (
                          <div className="score-detail">
                            <span>🧠 Semantic Match</span>
                            <span style={{ color: getScoreColor(results.semantic_score) }}>
                              {results.semantic_score}%
                            </span>
                          </div>
                        )}
                        {results.skill_score && (
                          <div className="score-detail">
                            <span>🛠️ Skill Match</span>
                            <span style={{ color: getScoreColor(results.skill_score) }}>
                              {results.skill_score}%
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Skill Analysis */}
                  {results.skill_match && (
                    <div className="skill-analysis glass-effect">
                      <h3>Skill Analysis</h3>
                      
                      <div className="skill-stats">
                        <div className="stat-card-mini">
                          <div className="stat-value">{results.skill_match.matched_skills?.length || 0}</div>
                          <div className="stat-label">✅ Matched</div>
                        </div>
                        <div className="stat-card-mini">
                          <div className="stat-value">{results.skill_match.missing_skills?.length || 0}</div>
                          <div className="stat-label">❌ Missing</div>
                        </div>
                        <div className="stat-card-mini">
                          <div className="stat-value">{results.skill_match.extra_skills?.length || 0}</div>
                          <div className="stat-label">➕ Extra</div>
                        </div>
                      </div>

                      <div className="skill-sections">
                        {results.skill_match.matched_skills?.length > 0 && (
                          <div className="skill-section matched">
                            <h4>✅ Matched Skills</h4>
                            <div className="skill-tags">
                              {results.skill_match.matched_skills.map(skill => (
                                <span key={skill} className="skill-tag matched">{skill}</span>
                              ))}
                            </div>
                          </div>
                        )}

                        {results.skill_match.missing_skills?.length > 0 && (
                          <div className="skill-section missing">
                            <h4>❌ Missing Skills</h4>
                            <div className="skill-tags">
                              {results.skill_match.missing_skills.map(skill => (
                                <span key={skill} className="skill-tag missing">{skill}</span>
                              ))}
                            </div>
                          </div>
                        )}

                        {results.skill_match.extra_skills?.length > 0 && (
                          <div className="skill-section extra">
                            <h4>➕ Additional Skills</h4>
                            <div className="skill-tags">
                              {results.skill_match.extra_skills.slice(0, 15).map(skill => (
                                <span key={skill} className="skill-tag extra">{skill}</span>
                              ))}
                              {results.skill_match.extra_skills.length > 15 && (
                                <span className="skill-tag more">+{results.skill_match.extra_skills.length - 15} more</span>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Resume Skills */}
                  {results.resume_skills && (
                    <div className="resume-skills glass-effect">
                      <h3>Skills Found in Your Resume</h3>
                      <div className="skill-tags">
                        {results.resume_skills.map(skill => (
                          <span key={skill} className="skill-tag resume">{skill}</span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Recommendations */}
                  {results.recommendations && (
                    <div className="recommendations glass-effect">
                      <h3>📝 Recommendations</h3>
                      {results.recommendations.strengths?.length > 0 && (
                        <div className="recommendation-section strengths">
                          <h4>💪 Your Strengths</h4>
                          <ul>
                            {results.recommendations.strengths.map((strength, i) => (
                              <li key={i}>{strength}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {results.recommendations.areas_for_improvement?.length > 0 && (
                        <div className="recommendation-section improvements">
                          <h4>📈 Areas to Improve</h4>
                          <ul>
                            {results.recommendations.areas_for_improvement.map((area, i) => (
                              <li key={i}>{area}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {results.recommendations.suggested_skills?.length > 0 && (
                        <div className="recommendation-section suggested">
                          <h4>🎯 Skills to Learn</h4>
                          <div className="skill-tags">
                            {results.recommendations.suggested_skills.map(skill => (
                              <span key={skill} className="skill-tag suggested">{skill}</span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </>
              )}

              {/* Analyze Mode Results */}
              {results.type === 'analyze' && (
                <>
                  <div className="resume-analysis-header glass-effect">
                    <h3>📄 Resume Analysis</h3>
                    <div className="analysis-meta">
                      <span className="meta-item">📁 {results.filename}</span>
                      <span className="meta-item">📝 {results.text_length} characters</span>
                      {results.timestamp && (
                        <span className="meta-item">🕐 {new Date(results.timestamp).toLocaleString()}</span>
                      )}
                    </div>
                  </div>

                  {/* Skills Summary */}
                  <div className="skills-summary">
                    <div className="stat-card">
                      <div className="stat-icon">🎯</div>
                      <div className="stat-value">{results.resume_skills?.length || 0}</div>
                      <div className="stat-label">Total Skills</div>
                    </div>
                    {results.summary && (
                      <div className="stat-card">
                        <div className="stat-icon">📚</div>
                        <div className="stat-value">{results.summary.categories_found || 0}</div>
                        <div className="stat-label">Categories</div>
                      </div>
                    )}
                    {results.summary && (
                      <div className="stat-card">
                        <div className="stat-icon">⭐</div>
                        <div className="stat-value">{results.summary.high_confidence_skills?.length || 0}</div>
                        <div className="stat-label">High Confidence</div>
                      </div>
                    )}
                  </div>

                  {/* Skills by Category */}
                  {results.skills_by_category && Object.keys(results.skills_by_category).length > 0 && (
                    <div className="skills-categories glass-effect">
                      <h3>📚 Skills by Category</h3>
                      {Object.entries(results.skills_by_category).map(([category, skills]) => (
                        <div key={category} className="category-section">
                          <h4>{category.replace(/_/g, ' ').toUpperCase()}</h4>
                          <div className="skill-tags">
                            {skills.map(skill => (
                              <span key={skill.skill} className="skill-tag resume">
                                {skill.skill}
                                {skill.confidence && skill.confidence > 0.7 && (
                                  <span className="confidence-badge">🔥</span>
                                )}
                              </span>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* All Skills */}
                  <div className="resume-skills glass-effect">
                    <h3>🎯 All Skills Found</h3>
                    <div className="skill-tags">
                      {results.resume_skills?.map(skill => (
                        <span key={skill} className="skill-tag resume">{skill}</span>
                      ))}
                    </div>
                  </div>

                  {/* Text Preview */}
                  {results.text_preview && (
                    <div className="text-preview glass-effect">
                      <h3>📝 Resume Preview</h3>
                      <p>{results.text_preview}...</p>
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="footer">
        <div className="footer-content">
          <p>✨ Powered by AI & FastAPI</p>
          <div className="footer-links">
            <span>Made with ❤️</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;