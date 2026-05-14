import { useState, useEffect } from 'react';
import { api, Resume, Position, MatchResult } from '../services/api';

type PageType = 'dashboard' | 'upload' | 'resumes' | 'positions' | 'match';

interface MatchResultProps {
  onNavigate: (page: PageType) => void;
}

function MatchResultPage({ onNavigate }: MatchResultProps) {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [positions, setPositions] = useState<Position[]>([]);
  const [selectedResume, setSelectedResume] = useState<string>('');
  const [selectedPosition, setSelectedPosition] = useState<string>('');
  const [matchResults, setMatchResults] = useState<MatchResult[]>([]);
  const [matching, setMatching] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [resumeResponse, positionResponse] = await Promise.all([
          api.getResumes(),
          api.getPositions(),
        ]);

        if (resumeResponse.status === 200) {
          setResumes(resumeResponse.data);
          console.log('Resumes loaded:', resumeResponse.data);
        }
        if (positionResponse.status === 200) {
          setPositions(positionResponse.data);
          console.log('Positions loaded:', positionResponse.data);
        }
      } catch (error) {
        console.error('Failed to fetch data:', error);
      }
    };

    fetchData();
  }, []);

  useEffect(() => {
    if (selectedResume) {
      fetchMatchResults(selectedResume);
    }
  }, [selectedResume]);

  const fetchMatchResults = async (resumeId: string) => {
    try {
      // 重新获取职位列表以确保数据最新
      const [matchResponse, positionResponse] = await Promise.all([
        api.getMatchResults(resumeId),
        api.getPositions(),
      ]);
      
      if (positionResponse.status === 200) {
        setPositions(positionResponse.data);
      }
      
      if (matchResponse.status === 200) {
        setMatchResults(matchResponse.data);
      }
    } catch (error) {
      console.error('Failed to fetch match results:', error);
    }
  };

  const handleMatch = async () => {
    console.log('handleMatch called');
    console.log('selectedResume:', selectedResume);
    console.log('selectedPosition:', selectedPosition);
    
    if (!selectedResume || !selectedPosition) {
      alert('请选择简历和职位');
      return;
    }

    setMatching(true);

    try {
      console.log('Calling api.matchResume...');
      const response = await api.matchResume(selectedResume, selectedPosition);
      console.log('Response:', response);
      
      if (response.status === 200 || response.status === 201) {
        await fetchMatchResults(selectedResume);
      } else {
        console.log('Unexpected status:', response.status);
        alert(`匹配失败，状态码: ${response.status}`);
      }
    } catch (error) {
      console.error('Failed to match:', error);
      alert('匹配失败，请查看控制台日志');
    } finally {
      setMatching(false);
    }
  };

  const handleDeleteMatchResult = async (matchId: string) => {
    if (!confirm('确定要删除这条匹配结果吗？')) {
      return;
    }

    setDeletingId(matchId);

    try {
      const response = await api.deleteMatchResult(matchId);
      if (response.status === 200) {
        setMatchResults(prev => prev.filter(r => r.id !== matchId));
      } else {
        alert('删除失败');
      }
    } catch (error) {
      console.error('Failed to delete match result:', error);
      alert('删除失败，请查看控制台日志');
    } finally {
      setDeletingId(null);
    }
  };

  const handleDeleteAllResults = async () => {
    if (!selectedResume) {
      return;
    }

    if (!confirm('确定要删除该简历的所有匹配结果吗？此操作不可恢复。')) {
      return;
    }

    setDeletingId('all');

    try {
      const response = await api.deleteAllMatchResultsForResume(selectedResume);
      if (response.status === 200) {
        setMatchResults([]);
        alert(`成功删除 ${response.data.deleted_count} 条匹配结果`);
      } else {
        alert('删除失败');
      }
    } catch (error) {
      console.error('Failed to delete all match results:', error);
      alert('删除失败，请查看控制台日志');
    } finally {
      setDeletingId(null);
    }
  };

  const completedResumes = resumes.filter(r => r.status === 'completed');
  const hasData = completedResumes.length > 0 && positions.length > 0;

  const getPositionInfo = (positionId: string) => {
    return positions.find(p => p.id === positionId);
  };

  const getResumeInfo = (resumeId: string) => {
    return resumes.find(r => r.id === resumeId);
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-blue-600';
    return 'text-yellow-600';
  };

  const getScoreBgColor = (score: number) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-blue-500';
    return 'bg-yellow-500';
  };

  const getScoreLabel = (score: number) => {
    if (score >= 80) return '高度匹配';
    if (score >= 60) return '匹配良好';
    return '匹配一般';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">智能匹配</h2>
          <p className="text-gray-500 mt-1">AI驱动的简历与职位匹配</p>
        </div>
      </div>

      {!hasData && (
        <div className="card text-center py-12 text-gray-500">
          <svg className="w-16 h-16 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p>请先上传简历并添加职位</p>
          <div className="flex gap-4 justify-center mt-4">
            <button onClick={() => onNavigate('upload')} className="btn-primary">
              上传简历
            </button>
            <button onClick={() => onNavigate('positions')} className="border border-gray-300 px-4 py-2 rounded-lg">
              添加职位
            </button>
          </div>
        </div>
      )}

      {hasData && (
        <>
          <div className="card">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">选择简历 *</label>
                <select
                  value={selectedResume}
                  onChange={(e) => setSelectedResume(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="">请选择简历</option>
                  {completedResumes.map((resume) => (
                    <option key={resume.id} value={resume.id}>
                      {resume.filename}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">选择职位 *</label>
                <select
                  value={selectedPosition}
                  onChange={(e) => setSelectedPosition(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="">请选择职位</option>
                  {positions.map((position) => (
                    <option key={position.id} value={position.id}>
                      {position.title}
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex items-end">
                <button
                  onClick={handleMatch}
                  disabled={matching || !selectedResume || !selectedPosition}
                  className="w-full btn-primary flex items-center justify-center gap-2"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  {matching ? '匹配中...' : '开始匹配'}
                </button>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">匹配结果</h3>
              {matchResults.length > 0 && selectedResume && (
                <button
                  onClick={handleDeleteAllResults}
                  disabled={deletingId === 'all'}
                  className="flex items-center gap-2 px-3 py-1.5 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                  {deletingId === 'all' ? '删除中...' : '清空结果'}
                </button>
              )}
            </div>
            
            {matchResults.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <svg className="w-16 h-16 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <p>暂无匹配结果</p>
                <p className="text-sm mt-1">选择简历和职位后点击"开始匹配"</p>
              </div>
            ) : (
              <div className="space-y-4">
                {matchResults.map((match) => {
                  const position = getPositionInfo(match.position_id);
                  const resume = getResumeInfo(match.resume_id);
                  
                  return (
                    <div key={match.id} className="p-4 border border-gray-100 rounded-xl hover:shadow-md transition-shadow">
                      <div className="flex items-start justify-between mb-4">
                        <div>
                          <div className="flex items-center gap-4">
                            <div>
                              <p className="font-semibold text-gray-900">
                                {position?.title || `职位 ${match.position_id.substring(0, 8)}...`}
                              </p>
                              <p className="text-sm text-gray-500">简历: {resume?.filename || `简历 ${match.resume_id.substring(0, 8)}...`}</p>
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center gap-3">
                          <div className="text-right">
                            <p className={`text-3xl font-bold ${getScoreColor(match.score)}`}>
                              {match.score}%
                            </p>
                            <span className={`text-sm ${getScoreColor(match.score)}`}>
                              {getScoreLabel(match.score)}
                            </span>
                          </div>
                          <button
                            onClick={() => handleDeleteMatchResult(match.id)}
                            disabled={deletingId === match.id}
                            className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                            title="删除此匹配结果"
                          >
                            {deletingId === match.id ? (
                              <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                              </svg>
                            ) : (
                              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                              </svg>
                            )}
                          </button>
                        </div>
                      </div>

                      <div className="mb-4">
                        <div className="flex items-center justify-between text-sm text-gray-500 mb-2">
                          <span>综合匹配度</span>
                          <span>{match.score}%</span>
                        </div>
                        <div className="bg-gray-100 rounded-full h-3">
                          <div
                            className={`h-3 rounded-full ${getScoreBgColor(match.score)}`}
                            style={{ width: `${match.score}%` }}
                          ></div>
                        </div>
                      </div>

                      {match.details && (
                        <div className="grid grid-cols-3 gap-4 mb-4">
                          <div className="text-center p-3 bg-gray-50 rounded-lg">
                            <p className="text-2xl font-bold text-blue-600">{match.details.skill_match}%</p>
                            <p className="text-xs text-gray-500 mt-1">技能匹配</p>
                          </div>
                          <div className="text-center p-3 bg-gray-50 rounded-lg">
                            <p className="text-2xl font-bold text-green-600">{match.details.experience_match}%</p>
                            <p className="text-xs text-gray-500 mt-1">经验匹配</p>
                          </div>
                          <div className="text-center p-3 bg-gray-50 rounded-lg">
                            <p className="text-2xl font-bold text-purple-600">{match.details.education_match}%</p>
                            <p className="text-xs text-gray-500 mt-1">学历匹配</p>
                          </div>
                        </div>
                      )}

                      {match.details && (
                        <div className="grid grid-cols-2 gap-4">
                          {match.details.matched_skills && match.details.matched_skills.length > 0 && (
                            <div>
                              <p className="text-sm font-medium text-gray-700 mb-2">
                                <span className="text-green-500">✓</span> 已匹配技能
                              </p>
                              <div className="flex flex-wrap gap-1">
                                {match.details.matched_skills.map((skill, index) => (
                                  <span key={index} className="px-2 py-0.5 bg-green-100 text-green-700 text-xs rounded-full">
                                    {skill}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {match.details.missing_skills && match.details.missing_skills.length > 0 && (
                            <div>
                              <p className="text-sm font-medium text-gray-700 mb-2">
                                <span className="text-red-500">✗</span> 缺失技能
                              </p>
                              <div className="flex flex-wrap gap-1">
                                {match.details.missing_skills.map((skill, index) => (
                                  <span key={index} className="px-2 py-0.5 bg-red-100 text-red-700 text-xs rounded-full">
                                    {skill}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      )}

                      {match.suggestions && match.suggestions.length > 0 && (
                        <div className="mt-4 pt-4 border-t border-gray-100">
                          <p className="text-sm font-medium text-gray-700 mb-3">
                            <span className="text-blue-500">💡</span> 优化建议
                          </p>
                          <div className="space-y-2">
                            {match.suggestions.map((suggestion, index) => (
                              <div
                                key={index}
                                className={`p-3 rounded-lg ${
                                  suggestion.priority === 'high'
                                    ? 'bg-red-50 border border-red-200'
                                    : suggestion.priority === 'medium'
                                    ? 'bg-yellow-50 border border-yellow-200'
                                    : 'bg-gray-50 border border-gray-200'
                                }`}
                              >
                                <div className="flex items-start gap-2">
                                  <span className={`mt-0.5 ${
                                    suggestion.priority === 'high'
                                      ? 'text-red-500'
                                      : suggestion.priority === 'medium'
                                      ? 'text-yellow-500'
                                      : 'text-gray-400'
                                  }`}>
                                    {suggestion.priority === 'high' ? '!' : suggestion.priority === 'medium' ? '⚡' : 'ℹ'}
                                  </span>
                                  <div className="flex-1">
                                    <p className="text-sm font-medium text-gray-800">{suggestion.title}</p>
                                    <p className="text-xs text-gray-600 mt-1">{suggestion.content}</p>
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default MatchResultPage;