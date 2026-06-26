import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, X } from 'lucide-react';
import './FileUpload.css';

const FileUpload = ({ onFileUpload }) => {
  const [file, setFile] = React.useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    const uploadedFile = acceptedFiles[0];
    if (uploadedFile && uploadedFile.type === 'application/pdf') {
      setFile(uploadedFile);
      onFileUpload(uploadedFile);
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxFiles: 1
  });

  const removeFile = () => {
    setFile(null);
    onFileUpload(null);
  };

  return (
    <div className="file-upload-container">
      {!file ? (
        <div 
          {...getRootProps()} 
          className={`dropzone ${isDragActive ? 'drag-active' : ''}`}
        >
          <input {...getInputProps()} />
          <Upload size={48} className="upload-icon" />
          {isDragActive ? (
            <p>Drop your resume here...</p>
          ) : (
            <>
              <p>Drag & drop your resume here</p>
              <p className="sub-text">or click to browse</p>
              <small>Only PDF files accepted (Max 10MB)</small>
            </>
          )}
        </div>
      ) : (
        <div className="file-info">
          <FileText size={24} className="file-icon" />
          <div className="file-details">
            <strong>{file.name}</strong>
            <small>{(file.size / 1024).toFixed(2)} KB</small>
          </div>
          <button onClick={removeFile} className="remove-file">
            <X size={20} />
          </button>
        </div>
      )}
    </div>
  );
};

export default FileUpload;