import { useState, useCallback } from 'react';
import { api } from '../services/api';

type PageType = 'dashboard' | 'upload' | 'resumes' | 'positions' | 'match';

interface ResumeUploadProps {
  onNavigate: (page: PageType) => void;
}

interface UploadFileStatus {
  file: File;
  progress: number;
  status: 'pending' | 'uploading' | 'completed' | 'failed';
  message: string;
}

interface ResumeParseStatus {
  filename: string;
  resume_id: string;
  status: 'pending' | 'completed' | 'failed';
  message: string;
}

function ResumeUpload({ onNavigate }: ResumeUploadProps) {
  const [uploading, setUploading] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<UploadFileStatus[]>([]);
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState<'success' | 'error'>('success');
  const [showResults, setShowResults] = useState(false);
  const [batchResult, setBatchResult] = useState<{
    total_count: number;
    success_count: number;
    failed_count: number;
    results: Array<{ filename: string; success: boolean; message: string; resume_id?: string }>;
  } | null>(null);
  const [parseStatuses, setParseStatuses] = useState<ResumeParseStatus[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  const handleFileChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      const validFiles: UploadFileStatus[] = [];
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const extension = file.name.split('.').pop()?.toLowerCase();
        if (['pdf', 'docx'].includes(extension || '')) {
          validFiles.push({
            file,
            progress: 0,
            status: 'pending',
            message: ''
          });
        }
      }
      setUploadedFiles(prev => [...prev, ...validFiles]);
      setMessage('');
      setShowResults(false);
      setBatchResult(null);
    }
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      const validFiles: UploadFileStatus[] = [];
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const extension = file.name.split('.').pop()?.toLowerCase();
        if (['pdf', 'docx'].includes(extension || '')) {
          validFiles.push({
            file,
            progress: 0,
            status: 'pending',
            message: ''
          });
        }
      }
      setUploadedFiles(prev => [...prev, ...validFiles]);
      setMessage('');
      setShowResults(false);
      setBatchResult(null);
    }
  }, []);

  const removeFile = useCallback((index: number) => {
    setUploadedFiles(prev => prev.filter((_, i) => i !== index));
  }, []);

  const refreshParseStatus = useCallback(async () => {
    if (!batchResult || batchResult.success_count === 0) return;
    
    setRefreshing(true);
    try {
      const statuses: ResumeParseStatus[] = [];
      for (const result of batchResult.results) {
        if (result.success && result.resume_id) {
          try {
            const response = await api.getResume(result.resume_id);
            if (response.status === 200) {
              const resume = response.data;
              statuses.push({
                filename: result.filename,
                resume_id: result.resume_id,
                status: resume.status as 'pending' | 'completed' | 'failed',
                message: resume.status === 'completed' ? '解析完成' : 
                         resume.status === 'failed' ? '解析失败' : '正在解析'
              });
            }
          } catch {
            statuses.push({
              filename: result.filename,
              resume_id: result.resume_id,
              status: 'pending',
              message: '正在解析'
            });
          }
        }
      }
      setParseStatuses(statuses);
      
      const allCompleted = statuses.every(s => s.status === 'completed' || s.status === 'failed');
      if (allCompleted) {
        const completedCount = statuses.filter(s => s.status === 'completed').length;
        setMessage(`${completedCount}/${statuses.length} 份简历解析完成`);
      }
    } finally {
      setRefreshing(false);
    }
  }, [batchResult]);

  const handleUpload = async () => {
    if (uploadedFiles.length === 0) {
      setMessage('请先选择文件');
      setMessageType('error');
      return;
    }

    setUploading(true);
    setMessage('');
    setShowResults(false);

    try {
      const filesToUpload = uploadedFiles.map(item => item.file);
      const response = await api.uploadResumes(filesToUpload);
      
      if (response.status === 201) {
        setBatchResult(response.data);
        setShowResults(true);
        setUploadedFiles([]);
        
        if (response.data.success_count === response.data.total_count) {
          setMessage(`全部 ${response.data.total_count} 份简历上传成功，正在解析...`);
          setMessageType('success');
        } else {
          setMessage(`${response.data.success_count}/${response.data.total_count} 份简历上传成功`);
          setMessageType('success');
        }
      } else {
        setMessage('上传失败，请重试');
        setMessageType('error');
      }
      setUploading(false);
    } catch (error) {
      console.error('Batch upload error:', error);
      setMessage('上传失败，请检查网络连接');
      setMessageType('error');
      setUploading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">上传简历</h2>
          <p className="text-gray-500 mt-1">支持PDF和Word格式的简历文件</p>
        </div>
      </div>

      <div className="card">
        <div
          className="border-2 border-dashed rounded-xl p-12 text-center hover:border-primary-400 transition-colors cursor-pointer"
          onClick={() => document.getElementById('file-input')?.click()}
          onDragOver={handleDragOver}
          onDrop={handleDrop}
        >
          <input
            id="file-input"
            type="file"
            accept=".pdf,.docx"
            multiple
            onChange={handleFileChange}
            className="hidden"
          />
          
          <div className="w-20 h-20 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-10 h-10 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          
          {uploadedFiles.length > 0 ? (
            <div>
              <p className="text-lg font-medium text-gray-900">已选择 {uploadedFiles.length} 个文件</p>
              <p className="text-sm text-gray-500 mt-1">点击下方列表可查看详情</p>
            </div>
          ) : (
            <div>
              <p className="text-lg font-medium text-gray-900">点击或拖放文件到此处</p>
              <p className="text-sm text-gray-500 mt-1">支持批量上传 PDF, DOCX 格式</p>
            </div>
          )}
        </div>

        {uploadedFiles.length > 0 && (
          <div className="mt-4 border border-gray-200 rounded-lg overflow-hidden">
            <div className="bg-gray-50 px-4 py-2 border-b border-gray-200">
              <p className="text-sm font-medium text-gray-700">已选择的文件</p>
            </div>
            <div className="divide-y divide-gray-100">
              {uploadedFiles.map((item, index) => (
                <div key={index} className="flex items-center justify-between px-4 py-3 hover:bg-gray-50">
                  <div className="flex items-center gap-3">
                    <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    <div>
                      <p className="text-sm font-medium text-gray-900">{item.file.name}</p>
                      <p className="text-xs text-gray-500">{(item.file.size / 1024).toFixed(2)} KB</p>
                    </div>
                  </div>
                  <button
                    onClick={() => removeFile(index)}
                    className="text-gray-400 hover:text-red-500 transition-colors"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {uploading && (
          <div className="mt-6 flex items-center justify-center">
            <svg className="animate-spin h-5 w-5 text-primary-600" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <span className="ml-2 text-sm text-gray-600">上传中...</span>
          </div>
        )}

        {message && (
          <div className={`mt-4 p-4 rounded-lg ${
            messageType === 'success' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'
          }`}>
            {message}
          </div>
        )}

        {showResults && batchResult && (
          <div className="mt-4 border border-gray-200 rounded-lg overflow-hidden">
            <div className="bg-gray-50 px-4 py-2 border-b border-gray-200 flex items-center justify-between">
              <p className="text-sm font-medium text-gray-700">上传结果</p>
              {batchResult.success_count > 0 && (
                <button
                  onClick={refreshParseStatus}
                  disabled={refreshing}
                  className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1"
                >
                  {refreshing ? (
                    <>
                      <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                      </svg>
                      刷新中
                    </>
                  ) : (
                    <>
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                      </svg>
                      刷新状态
                    </>
                  )}
                </button>
              )}
            </div>
            <div className="divide-y divide-gray-100">
              {batchResult.results.map((result, index) => {
                const parseStatus = parseStatuses.find(s => s.filename === result.filename);
                const currentMessage = parseStatus?.message || result.message;
                const isCompleted = parseStatus?.status === 'completed';
                const isFailed = parseStatus?.status === 'failed';
                
                return (
                  <div key={index} className="flex items-center justify-between px-4 py-3 hover:bg-gray-50">
                    <div className="flex items-center gap-3">
                      <div className={`w-5 h-5 rounded-full flex items-center justify-center ${
                        isCompleted ? 'bg-green-100' : isFailed ? 'bg-red-100' : result.success ? 'bg-blue-100' : 'bg-red-100'
                      }`}>
                        {isCompleted ? (
                          <svg className="w-3 h-3 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                          </svg>
                        ) : isFailed ? (
                          <svg className="w-3 h-3 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M6 18L18 6M6 6l12 12" />
                          </svg>
                        ) : result.success ? (
                          <svg className="w-3 h-3 text-blue-600 animate-spin" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                          </svg>
                        ) : (
                          <svg className="w-3 h-3 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M6 18L18 6M6 6l12 12" />
                          </svg>
                        )}
                      </div>
                      <div>
                        <p className="text-sm font-medium text-gray-900">{result.filename}</p>
                        <p className={`text-xs ${isCompleted ? 'text-green-600' : isFailed ? 'text-red-600' : 'text-gray-500'}`}>
                          {currentMessage}
                        </p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        <div className="flex gap-4 mt-6">
          <button
            onClick={() => onNavigate('dashboard')}
            className="flex-1 py-3 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 transition-colors"
          >
            返回
          </button>
          <button
            onClick={handleUpload}
            disabled={uploading}
            className="flex-1 btn-primary"
          >
            {uploading ? '上传中...' : `上传简历 (${uploadedFiles.length})`}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ResumeUpload;
