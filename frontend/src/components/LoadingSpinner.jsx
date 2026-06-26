import React from 'react';
import { ThreeDots } from 'react-loader-spinner';
import './LoadingSpinner.css';

const LoadingSpinner = () => {
  return (
    <div className="loading-overlay">
      <ThreeDots
        height="80"
        width="80"
        radius="9"
        color="#6366f1"
        ariaLabel="three-dots-loading"
        visible={true}
      />
      <p>Analyzing your resume...</p>
    </div>
  );
};

export default LoadingSpinner;