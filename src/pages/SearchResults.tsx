import { useState, useEffect } from 'react';
import { api, Resume, Position } from '../services/api';

interface SearchResultsProps {
  keyword: string;
  onNavigate: (page: string, id?: string) => void;
}

function SearchResults({ keyword, onNavigate }: SearchResultsProps) {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [positions, setPositions] = useState<Position[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchResults = async () => {
      setLoading(true);
      try {
        const [resumeResponse, positionResponse] = await Promise.all([
          api.searchResumes(keyword),
          api.searchPositions(keyword),
        ]);
        
        if (resumeResponse.status === 200) {
          setResumes(resumeResponse.data);
        }
        
        if (positionResponse.status === 200) {
          setPositions(positionResponse.data);
        }
      } catch (error) {
        console.error('Search failed:', error);
      } finally {
        setLoading(false);
      }
    };

    if (keyword.trim()) {
      fetchResults();
    }
  }, [keyword]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">搜索结果</h2>
          <p className="text-gray-500 mt-1">
            搜索 "{keyword}" 共找到 {resumes.length + positions.length} 条结果
          </p>
        </div>
      </div>

      {resumes.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">简历</h3>
            <span className="text-sm text-gray-500">{resumes.length} 条</span>
          </div>
          <div className="space-y-3">
            {resumes.map((resume) => (
              <div
                key={resume.id}
                onClick={() => onNavigate('resumes', resume.id)}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                    <svg className="w-5 h-5 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <div>
                    <p className="font-medium text-gray-700">{resume.filename}</p>
                    <p className="text-sm text-gray-500">
                      {resume.status === 'completed' ? '已解析' : resume.status === 'pending' ? '解析中' : '解析失败'}
                    </p>
                  </div>
                </div>
                <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            ))}
          </div>
        </div>
      )}

      {positions.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">职位</h3>
            <span className="text-sm text-gray-500">{positions.length} 条</span>
          </div>
          <div className="space-y-3">
            {positions.map((position) => (
              <div
                key={position.id}
                onClick={() => onNavigate('positions', position.id)}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                    <svg className="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                    </svg>
                  </div>
                  <div>
                    <p className="font-medium text-gray-700">{position.title}</p>
                    <p className="text-sm text-gray-500">{position.company || '未指定公司'}</p>
                  </div>
                </div>
                <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            ))}
          </div>
        </div>
      )}

      {resumes.length === 0 && positions.length === 0 && (
        <div className="card text-center py-12">
          <svg className="w-16 h-16 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <h3 className="text-lg font-medium text-gray-900 mb-2">未找到匹配结果</h3>
          <p className="text-gray-500">尝试使用其他关键词搜索</p>
        </div>
      )}
    </div>
  );
}

export default SearchResults;
