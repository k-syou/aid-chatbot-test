import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import ChatInterface from '../components/ChatInterface';
import './ChatPage.css';

const ChatPage: React.FC = () => {
  const { serviceId } = useParams<{ serviceId: string }>();
  const navigate = useNavigate();

  const getServiceInfo = (id: string) => {
    const services = {
      hr: { name: '인사 서비스', icon: '👥', color: '#667eea' },
      finance: { name: '재무 서비스', icon: '💰', color: '#764ba2' },
      it: { name: 'IT 서비스', icon: '💻', color: '#f093fb' },
      general: { name: '일반 문의', icon: '📋', color: '#f5576c' }
    };
    return services[id as keyof typeof services] || services.general;
  };

  const serviceInfo = getServiceInfo(serviceId || 'general');

  const handleBackToServices = () => {
    navigate('/');
  };

  return (
    <div className="chat-page">
      <div className="chat-page-header">
        <button 
          className="back-button"
          onClick={handleBackToServices}
        >
          ← 서비스 선택으로 돌아가기
        </button>
        <div className="service-info">
          <span className="service-icon">{serviceInfo.icon}</span>
          <span className="service-name">{serviceInfo.name}</span>
        </div>
      </div>
      
      <div className="chat-interface-wrapper">
        <ChatInterface />
      </div>
    </div>
  );
};

export default ChatPage;
