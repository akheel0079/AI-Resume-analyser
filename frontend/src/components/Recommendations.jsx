import React from 'react';
import { Lightbulb, TrendingUp, AlertTriangle, BookOpen } from 'lucide-react';
import './Recommendations.css';

const Recommendations = ({ recommendations }) => {
  const getIcon = (strength) => {
    if (strength.includes('Strong') || strength.includes('Good')) {
      return <TrendingUp size={18} />;
    }
    return <Lightbulb size={18} />;
  };

  return (
    <div className="recommendations-container">
      <h3>
        <Lightbulb size={20} />
        Recommendations
      </h3>
      
      {recommendations.strengths && recommendations.strengths.length > 0 && (
        <div className="recommendation-section strengths">
          <h4>Strengths</h4>
          <ul>
            {recommendations.strengths.map((strength, idx) => (
              <li key={idx}>
                {getIcon(strength)}
                <span>{strength}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
      
      {recommendations.areas_for_improvement && 
       recommendations.areas_for_improvement.length > 0 && (
        <div className="recommendation-section improvements">
          <h4>Areas for Improvement</h4>
          <ul>
            {recommendations.areas_for_improvement.map((area, idx) => (
              <li key={idx}>
                <AlertTriangle size={18} />
                <span>{area}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
      
      {recommendations.suggested_skills && 
       recommendations.suggested_skills.length > 0 && (
        <div className="recommendation-section suggested-skills">
          <h4>
            <BookOpen size={18} />
            Suggested Skills to Learn
          </h4>
          <div className="skill-tags">
            {recommendations.suggested_skills.map(skill => (
              <span key={skill} className="suggested-skill">
                + {skill}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Recommendations;