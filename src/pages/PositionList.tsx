import { useState, useEffect } from 'react';
import { api, Position } from '../services/api';

type PageType = 'dashboard' | 'upload' | 'resumes' | 'positions' | 'match';

interface PositionListProps {
  onNavigate: (page: PageType) => void;
}

function PositionList({ onNavigate }: PositionListProps) {
  const [positions, setPositions] = useState<Position[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editingPosition, setEditingPosition] = useState<Position | null>(null);
  const [formData, setFormData] = useState({
    title: '',
    company: '',
    description: '',
    requiredSkills: '',
    experience: '',
    education: '',
  });

  useEffect(() => {
    const fetchPositions = async () => {
      try {
        const response = await api.getPositions();
        if (response.status === 200) {
          setPositions(response.data);
        }
      } catch (error) {
        console.error('Failed to fetch positions:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchPositions();
  }, []);

  const handleSubmit = async () => {
    if (!formData.title.trim()) {
      alert('请输入职位名称');
      return;
    }

    const positionData = {
      title: formData.title,
      company: formData.company || null,
      description: formData.description || null,
      requirements: {
        skills: formData.requiredSkills.split(',').map(s => s.trim()).filter(Boolean),
        experience: formData.experience,
        education: formData.education,
      },
    };

    try {
      if (isEditing && editingPosition) {
        await api.updatePosition(editingPosition.id, positionData);
      } else {
        await api.createPosition(positionData);
      }

      const response = await api.getPositions();
      if (response.status === 200) {
        setPositions(response.data);
      }

      setShowModal(false);
      setFormData({
        title: '',
        company: '',
        description: '',
        requiredSkills: '',
        experience: '',
        education: '',
      });
      setIsEditing(false);
      setEditingPosition(null);
    } catch (error) {
      console.error('Failed to save position:', error);
    }
  };

  const handleEdit = (position: Position) => {
    setIsEditing(true);
    setEditingPosition(position);
    setFormData({
      title: position.title,
      company: position.company || '',
      description: position.description || '',
      requiredSkills: position.requirements?.skills?.join(', ') || '',
      experience: position.requirements?.experience || '',
      education: position.requirements?.education || '',
    });
    setShowModal(true);
  };

  const handleDelete = async (positionId: string) => {
    if (!window.confirm('确定要删除这个职位吗？')) return;

    try {
      const response = await api.deletePosition(positionId);
      if (response.status === 204) {
        setPositions(positions.filter(p => p.id !== positionId));
      }
    } catch (error) {
      console.error('Failed to delete position:', error);
    }
  };

  const handleOpenModal = () => {
    setIsEditing(false);
    setEditingPosition(null);
    setFormData({
      title: '',
      company: '',
      description: '',
      requiredSkills: '',
      experience: '',
      education: '',
    });
    setShowModal(true);
  };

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
          <h2 className="text-2xl font-bold text-gray-900">职位管理</h2>
          <p className="text-gray-500 mt-1">管理您的职位列表</p>
        </div>
        <button onClick={handleOpenModal} className="btn-primary flex items-center gap-2">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          添加职位
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {positions.length === 0 ? (
          <div className="col-span-full text-center py-12 text-gray-500">
            <svg className="w-16 h-16 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
            </svg>
            <p>暂无职位，请先添加</p>
          </div>
        ) : (
          positions.map((position) => (
            <div key={position.id} className="card">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="font-semibold text-gray-900">{position.title}</h3>
                  {position.company && (
                    <p className="text-sm text-gray-500">{position.company}</p>
                  )}
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => handleEdit(position)}
                    className="p-2 text-gray-400 hover:text-blue-500 hover:bg-blue-50 rounded-lg transition-colors"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                    </svg>
                  </button>
                  <button
                    onClick={() => handleDelete(position.id)}
                    className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  </button>
                </div>
              </div>

              {position.description && (
                <p className="text-sm text-gray-600 mb-4 line-clamp-2">{position.description}</p>
              )}

              {position.requirements && (
                <div className="space-y-3">
                  {position.requirements.skills && position.requirements.skills.length > 0 && (
                    <div>
                      <p className="text-xs text-gray-500 mb-1">技能要求</p>
                      <div className="flex flex-wrap gap-1">
                        {position.requirements.skills.map((skill, index) => (
                          <span key={index} className="px-2 py-0.5 bg-blue-100 text-blue-700 text-xs rounded-full">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {position.requirements.experience && (
                    <div className="flex items-center gap-2">
                      <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                      </svg>
                      <span className="text-sm text-gray-600">{position.requirements.experience}经验</span>
                    </div>
                  )}

                  {position.requirements.education && (
                    <div className="flex items-center gap-2">
                      <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                      </svg>
                      <span className="text-sm text-gray-600">{position.requirements.education}</span>
                    </div>
                  )}
                </div>
              )}

              <button
                onClick={() => onNavigate('match')}
                className="w-full mt-4 py-2 border border-primary-300 text-primary-600 font-medium rounded-lg hover:bg-primary-50 transition-colors"
              >
                匹配简历
              </button>
            </div>
          ))
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl w-full max-w-md">
            <div className="flex items-center justify-between p-4 border-b">
              <h3 className="text-lg font-semibold">{isEditing ? '编辑职位' : '添加职位'}</h3>
              <button
                onClick={() => setShowModal(false)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <svg className="w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="p-4 space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">职位名称 *</label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  placeholder="例如：后端开发工程师"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">公司名称</label>
                <input
                  type="text"
                  value={formData.company}
                  onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  placeholder="例如：科技有限公司"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">职位描述</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  rows={3}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  placeholder="简单描述职位职责..."
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">技能要求</label>
                <input
                  type="text"
                  value={formData.requiredSkills}
                  onChange={(e) => setFormData({ ...formData, requiredSkills: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  placeholder="多个技能用逗号分隔"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">工作经验</label>
                  <select
                    value={formData.experience}
                    onChange={(e) => setFormData({ ...formData, experience: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="">不限</option>
                    <option value="1年以下">1年以下</option>
                    <option value="1-2年">1-2年</option>
                    <option value="2-3年">2-3年</option>
                    <option value="3-5年">3-5年</option>
                    <option value="5-8年">5-8年</option>
                    <option value="8年以上">8年以上</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">学历要求</label>
                  <select
                    value={formData.education}
                    onChange={(e) => setFormData({ ...formData, education: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="">不限</option>
                    <option value="大专">大专</option>
                    <option value="本科">本科</option>
                    <option value="硕士">硕士</option>
                    <option value="博士">博士</option>
                  </select>
                </div>
              </div>
            </div>

            <div className="flex gap-4 p-4 border-t">
              <button
                onClick={() => setShowModal(false)}
                className="flex-1 py-2 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50"
              >
                取消
              </button>
              <button
                onClick={handleSubmit}
                className="flex-1 btn-primary"
              >
                {isEditing ? '保存修改' : '添加职位'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default PositionList;
