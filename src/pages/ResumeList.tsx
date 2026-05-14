import { useState, useEffect } from 'react';
import { api, Resume } from '../services/api';

type PageType = 'dashboard' | 'upload' | 'resumes' | 'positions' | 'match';

interface ResumeListProps {
  onNavigate: (page: PageType) => void;
}

function ResumeList({ onNavigate }: ResumeListProps) {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedResume, setSelectedResume] = useState<Resume | null>(null);
  const [showDetail, setShowDetail] = useState(false);

  useEffect(() => {
    const fetchResumes = async () => {
      try {
        const response = await api.getResumes();
        if (response.status === 200) {
          setResumes(response.data);
        }
      } catch (error) {
        console.error('Failed to fetch resumes:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchResumes();
  }, []);

  const handleDelete = async (resumeId: string) => {
    if (!window.confirm('确定要删除这份简历吗？')) return;
    
    try {
      const response = await api.deleteResume(resumeId);
      if (response.status === 204) {
        setResumes(resumes.filter(r => r.id !== resumeId));
        if (selectedResume?.id === resumeId) {
          setSelectedResume(null);
          setShowDetail(false);
        }
      }
    } catch (error) {
      console.error('Failed to delete resume:', error);
    }
  };

  const handleViewDetail = (resume: Resume) => {
    setSelectedResume(resume);
    setShowDetail(true);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="flex gap-6">
      <div className="flex-1">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">简历管理</h2>
            <p className="text-gray-500 mt-1">管理您上传的简历文件</p>
          </div>
          <button
            onClick={() => onNavigate('upload')}
            className="btn-primary flex items-center gap-2"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
            上传简历
          </button>
        </div>

        <div className="card">
          {resumes.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <svg className="w-16 h-16 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <p>暂无简历，请先上传</p>
            </div>
          ) : (
            <div className="space-y-3">
              {resumes.map((resume) => (
                <div
                  key={resume.id}
                  className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                    selectedResume?.id === resume.id
                      ? 'border-primary-400 bg-primary-50'
                      : 'border-gray-100 hover:border-gray-200'
                  }`}
                  onClick={() => handleViewDetail(resume)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center">
                        <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                      </div>
                      <div>
                        <p className="font-medium text-gray-900">{resume.filename}</p>
                        <p className="text-sm text-gray-500">
                          创建于 {new Date(resume.created_at).toLocaleDateString('zh-CN')}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={`px-3 py-1 text-sm rounded-full ${
                        resume.status === 'completed' ? 'bg-green-100 text-green-700' :
                        resume.status === 'pending' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
                      }`}>
                        {resume.status === 'completed' ? '已解析' : 
                         resume.status === 'pending' ? '解析中' : '解析失败'}
                      </span>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(resume.id);
                        }}
                        className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
                      >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {showDetail && selectedResume && (
        <div className="w-96">
          <div className="card sticky top-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">简历详情</h3>
              <button
                onClick={() => setShowDetail(false)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <p className="text-sm text-gray-500">文件名</p>
                <p className="font-medium text-gray-900">{selectedResume.filename}</p>
              </div>

              <div>
                <p className="text-sm text-gray-500">状态</p>
                <span className={`px-3 py-1 text-sm rounded-full ${
                  selectedResume.status === 'completed' ? 'bg-green-100 text-green-700' :
                  selectedResume.status === 'pending' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
                }`}>
                  {selectedResume.status === 'completed' ? '已解析' : 
                   selectedResume.status === 'pending' ? '解析中' : '解析失败'}
                </span>
              </div>

              {selectedResume.parsed_data && (
                <>
                  {selectedResume.parsed_data.name && (
                    <div>
                      <p className="text-sm text-gray-500">姓名</p>
                      <p className="font-medium text-gray-900">{selectedResume.parsed_data.name}</p>
                    </div>
                  )}

                  {selectedResume.parsed_data.email && (
                    <div>
                      <p className="text-sm text-gray-500">邮箱</p>
                      <p className="font-medium text-gray-900">{selectedResume.parsed_data.email}</p>
                    </div>
                  )}

                  {selectedResume.parsed_data.phone && (
                    <div>
                      <p className="text-sm text-gray-500">电话</p>
                      <p className="font-medium text-gray-900">{selectedResume.parsed_data.phone}</p>
                    </div>
                  )}

                  {selectedResume.parsed_data.skills && selectedResume.parsed_data.skills.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-500">技能</p>
                      <div className="flex flex-wrap gap-2 mt-2">
                        {selectedResume.parsed_data.skills.map((skill, index) => (
                          <span key={index} className="px-2 py-1 bg-blue-100 text-blue-700 text-sm rounded-full">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {selectedResume.parsed_data.education && selectedResume.parsed_data.education.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-500">教育背景</p>
                      <div className="space-y-2 mt-2">
                        {selectedResume.parsed_data.education.map((edu, index) => (
                          <div key={index} className="p-3 bg-gray-50 rounded-lg">
                            <p className="font-medium text-gray-900">{edu.school}</p>
                            <p className="text-sm text-gray-500">{edu.degree}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ResumeList;
