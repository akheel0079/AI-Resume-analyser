import React from 'react';
import SkillMatchChart from './SkillMatchChart';
import Recommendations from './Recommendations';
import { CheckCircle, XCircle, AlertCircle, TrendingUp } from 'lucide-react';
import './ResultsDisplay.css';

const ResultsDisplay = ({ results }) => {
  const getScoreColor = (score) => {
    if (score >= 70) return '#10b981';
    if (score >= 50) return '#f59e0b';
    return '#ef4444';
  };

  const getScoreEmoji = (score) => {
    if (score >= 70) return '🎉';
    if (score >= 50) return '📈';
    return '💪';
  };

  const formatScore = (score) => {
    return typeof score === 'number' ? score.toFixed(2) : score;
  };

  return (
    <div className="results-container">
      <h2>Analysis Results</h2>
      
      {results.match_score && (
        <div className="score-card">
          <div className="score-header">
            <h3>Overall Match Score</h3>
            <div className="score-value" style={{ color: getScoreColor(results.match_score) }}>
              {getScoreEmoji(results.match_score)} {formatScore(results.match_score)}%
            </div>
          </div>
          <div className="score-details">
            {results.semantic_score && (
              <div className="score-detail">
                <span>Semantic Match:</span>
                <span style={{ color: getScoreColor(results.semantic_score) }}>
                  {formatScore(results.semantic_score)}%
                </span>
              </div>
            )}
            {results.skill_score && (
              <div className="score-detail">
                <span>Skill Match:</span>
                <span style={{ color: getScoreColor(results.skill_score) }}>
                  {formatScore(results.skill_score)}%
                </span>
              </div>
            )}
          </div>
        </div>
      )}

      {results.skill_match && (
        <div className="skill-match-section">
          <h3>Skill Analysis</h3>
          <SkillMatchChart 
            matchedSkills={results.skill_match.matched_skills}
            missingSkills={results.skill_match.missing_skills}
            extraSkills={results.skill_match.extra_skills}
          />
          
          <div className="skill-lists">
            <div className="skill-list matched">
              <h4>
                <CheckCircle size={18} />
                Matched Skills ({results.skill_match.matched_skills.length})
              </h4>
              <div className="skill-tags">
                {results.skill_match.matched_skills.map(skill => (
                  <span key={skill} className="skill-tag matched">
                    {skill}
                  </span>
                ))}
              </div>
            </div>
            
            {results.skill_match.missing_skills.length > 0 && (
              <div className="skill-list missing">
                <h4>
                  <XCircle size={18} />
                  Missing Skills ({results.skill_match.missing_skills.length})
                </h4>
                <div className="skill-tags">
                  {results.skill_match.missing_skills.map(skill => (
                    <span key={skill} className="skill-tag missing">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}
            
            {results.skill_match.extra_skills.length > 0 && (
              <div className="skill-list extra">
                <h4>
                  <AlertCircle size={18} />
                  Additional Skills ({results.skill_match.extra_skills.length})
                </h4>
                <div className="skill-tags">
                  {results.skill_match.extra_skills.slice(0, 10).map(skill => (
                    <span key={skill} className="skill-tag extra">
                      {skill}
                    </span>
                  ))}
                </div>
                {results.skill_match.extra_skills.length > 10 && (
                  <small>+{results.skill_match.extra_skills.length - 10} more</small>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {results.resume_skills && (
        <div className="resume-skills">
          <h3>
            <TrendingUp size={18} />
            Skills Found in Resume ({results.resume_skills.length})
          </h3>
          <div className="skill-tags">
            {results.resume_skills.map(skill => (
              <span key={skill} className="skill-tag resume">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {results.recommendations && (
        <Recommendations recommendations={results.recommendations} />
      )}

      {results.job_skills && (
        <div className="job-skills">
          <h3>Job Requirements ({results.job_skills.length})</h3>
          <div className="skill-tags">
            {results.job_skills.map(skill => (
              <span key={skill} className="skill-tag job">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ResultsDisplay;