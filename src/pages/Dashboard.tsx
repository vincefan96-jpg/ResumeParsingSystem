import { useState, useEffect } from 'react';
import { api, Resume, MatchResult, Position } from '../services/api';

type PageType = 'dashboard' | 'upload' | 'resumes' | 'positions' | 'match';

interface DashboardProps {
  onNavigate: (page: PageType) => void;
}

function Dashboard({ onNavigate }: DashboardProps) {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [positions, setPositions] = useState<Position[]>([]);
  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [todayCount, setTodayCount] = useState<number>(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [resumeResponse, positionResponse, matchResponse, todayResponse] = await Promise.all([
          api.getResumes(),
          api.getPositions(),
          api.getMatchHistory(),
          api.getTodayResumesCount(),
        ]);
        
        if (resumeResponse.status === 200) {
          setResumes(resumeResponse.data);
        }
        
        if (positionResponse.status === 200) {
          setPositions(positionResponse.data);
        }
        
        if (matchResponse.status === 200) {
          setMatches(matchResponse.data);
        }
        
        if (todayResponse.status === 200) {
          setTodayCount(todayResponse.data.count);
        }
      } catch (error) {
        console.error('Failed to fetch data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const completedResumes = resumes.filter(r => r.status === 'completed');
  const averageMatch = matches.length > 0 
    ? Math.round(matches.reduce((sum, m) => sum + m.score, 0) / matches.length) 
    : 0;

  const stats = [
    { label: '已解析简历', value: completedResumes.length.toString(), color: 'blue' as const },
    { label: '职位匹配', value: matches.length.toString(), color: 'green' as const },
    { label: '平均匹配度', value: `${averageMatch}%`, color: 'purple' as const },
    { label: '今日新增', value: todayCount.toString(), color: 'orange' as const },
  ];

  const recentResumes = resumes.slice(0, 4).map(resume => ({
    id: resume.id,
    name: resume.filename,
    status: resume.status === 'completed' ? '已解析' : resume.status === 'pending' ? '解析中' : '解析失败',
    date: new Date(resume.created_at).toLocaleDateString('zh-CN'),
  }));

  const recentMatches = matches.slice(0, 3).map(match => {
    const position = positions.find(p => p.id === match.position_id);
    return {
      id: match.id,
      resume: resumes.find(r => r.id === match.resume_id)?.filename || '未知简历',
      position: position?.title || `职位 ${match.position_id.slice(0, 8)}`,
      score: `${match.score}%`,
      status: match.score >= 80 ? '高度匹配' : match.score >= 60 ? '匹配良好' : '匹配一般',
    };
  });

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
          <h2 className="text-2xl font-bold text-gray-900">欢迎回来</h2>
          <p className="text-gray-500 mt-1">以下是您的简历解析概览</p>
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

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <div key={stat.label} className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{stat.label}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
              </div>
              <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                stat.color === 'blue' ? 'bg-blue-100' :
                stat.color === 'green' ? 'bg-green-100' :
                stat.color === 'purple' ? 'bg-purple-100' : 'bg-orange-100'
              }`}>
                <svg className={`w-6 h-6 ${
                  stat.color === 'blue' ? 'text-blue-600' :
                  stat.color === 'green' ? 'text-green-600' :
                  stat.color === 'purple' ? 'text-purple-600' : 'text-orange-600'
                }`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  {stat.color === 'blue' && <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />}
                  {stat.color === 'green' && <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />}
                  {stat.color === 'purple' && <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />}
                  {stat.color === 'orange' && <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />}
                </svg>
              </div>
            </div>
            
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">最近上传的简历</h3>
            <button
              onClick={() => onNavigate('resumes')}
              className="text-sm text-primary-600 hover:text-primary-700 font-medium"
            >
              查看全部
            </button>
          </div>
          <div className="space-y-3">
            {recentResumes.length > 0 ? (
              recentResumes.map((resume) => (
                <div key={resume.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                      <svg className="w-5 h-5 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                    </div>
                    <div>
                      <p className="font-medium text-gray-700 truncate max-w-[200px]">{resume.name}</p>
                      <p className="text-sm text-gray-500">{resume.date}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      resume.status === '已解析' ? 'bg-green-100 text-green-700' :
                      resume.status === '解析中' ? 'bg-yellow-100 text-yellow-700' : 'bg-gray-100 text-gray-700'
                    }`}>
                      {resume.status}
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-8 text-gray-500">
                <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <p>暂无简历，请先上传</p>
              </div>
            )}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">最近匹配结果</h3>
            <button
              onClick={() => onNavigate('match')}
              className="text-sm text-primary-600 hover:text-primary-700 font-medium"
            >
              查看全部
            </button>
          </div>
          <div className="space-y-4">
            {recentMatches.length > 0 ? (
              recentMatches.map((match) => (
                <div key={match.id} className="p-4 border border-gray-100 rounded-lg">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="font-medium text-gray-700 truncate max-w-[150px]">{match.resume}</p>
                      <p className="text-sm text-gray-500">匹配职位: {match.position}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-2xl font-bold text-primary-600">{match.score}</p>
                      <span className={`text-xs ${
                        match.status === '高度匹配' ? 'text-green-600' :
                        match.status === '匹配良好' ? 'text-blue-600' : 'text-yellow-600'
                      }`}>
                        {match.status}
                      </span>
                    </div>
                  </div>
                  <div className="mt-3">
                    <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                      <span>匹配度</span>
                      <span>{match.score}</span>
                    </div>
                    <div className="bg-gray-100 rounded-full h-2">
                      <div className={`h-2 rounded-full ${
                        parseInt(match.score) >= 80 ? 'bg-green-500' :
                        parseInt(match.score) >= 60 ? 'bg-blue-500' : 'bg-yellow-500'
                      }`} style={{ width: match.score }}></div>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-8 text-gray-500">
                <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <p>暂无匹配结果</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
