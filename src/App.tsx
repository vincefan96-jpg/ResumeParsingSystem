import { useState, useEffect } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import Header from './components/Header';
import Sidebar, { PageType } from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import ResumeUpload from './pages/ResumeUpload';
import ResumeList from './pages/ResumeList';
import PositionList from './pages/PositionList';
import MatchResult from './pages/MatchResult';
import SearchResults from './pages/SearchResults';
import AuthPage from './pages/AuthPage';
import { api } from './services/api';

function AppContent() {
  const [currentPage, setCurrentPage] = useState<PageType>('dashboard');
  const [matchCount, setMatchCount] = useState<number>(0);
  const [searchKeyword, setSearchKeyword] = useState<string>('');
  const { isAuthenticated, isLoading } = useAuth();

  useEffect(() => {
    if (!isAuthenticated) {
      return;
    }

    const fetchMatchCount = async () => {
      try {
        const response = await api.getMatchHistory();
        if (response.status === 200) {
          setMatchCount(response.data.length);
        }
      } catch (error) {
        console.error('Failed to fetch match count:', error);
      }
    };

    fetchMatchCount();
  }, [isAuthenticated, currentPage]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <AuthPage onLoginSuccess={() => setCurrentPage('dashboard')} />;
  }

  const handleSearch = (keyword: string) => {
    setSearchKeyword(keyword);
    if (keyword.trim()) {
      setCurrentPage('search');
    } else {
      setCurrentPage('dashboard');
    }
  };

  const handleNavigate = (page: string, id?: string) => {
    if (page === 'resumes' || page === 'positions') {
      setCurrentPage(page as PageType);
    } else {
      setCurrentPage(page as PageType);
    }
    if (!id) {
      setSearchKeyword('');
    }
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'dashboard':
        return <Dashboard onNavigate={handleNavigate} />;
      case 'upload':
        return <ResumeUpload onNavigate={handleNavigate} />;
      case 'resumes':
        return <ResumeList onNavigate={handleNavigate} />;
      case 'positions':
        return <PositionList onNavigate={handleNavigate} />;
      case 'match':
        return <MatchResult onNavigate={handleNavigate} />;
      case 'search':
        return <SearchResults keyword={searchKeyword} onNavigate={handleNavigate} />;
      default:
        return <Dashboard onNavigate={handleNavigate} />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header onSearch={handleSearch} searchKeyword={searchKeyword} />
      <div className="flex">
        <Sidebar currentPage={currentPage} onPageChange={handleNavigate} matchCount={matchCount} />
        <main className="flex-1 p-6">
          {renderPage()}
        </main>
      </div>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
