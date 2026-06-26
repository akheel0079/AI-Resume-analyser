import React from 'react';
import { Briefcase } from 'lucide-react';
import './JobDescriptionInput.css';

const JobDescriptionInput = ({ value, onChange }) => {
  return (
    <div className="job-description-container">
      <div className="input-header">
        <Briefcase size={20} />
        <label>Job Description</label>
      </div>
      <textarea
        className="job-description-textarea"
        placeholder="Paste the job description here..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
        rows={8}
      />
      <small className="character-count">
        {value.length} characters
      </small>
    </div>
  );
};

export default JobDescriptionInput;